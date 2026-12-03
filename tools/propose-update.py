#!/usr/bin/env python3
"""Hosted-only, human-reviewed pin/changelog/release proposals; never deploy."""
import copy
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('release_tools', ROOT / 'tools/release.py')
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
discovery = release.discovery


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Recipe layout changed; require manual update')
    return text.replace(old, new)


def inspect_ama(uri, expected_hash):
    # Only disposable hosted scratch. No extraction paths, vendor code execution,
    # retained archive, distribution maintainer scripts or release binary assets.
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise ValueError('Vendor archive inspection is hosted-only')
    with tempfile.TemporaryDirectory() as folder:
        archive = Path(folder) / 'payload.zip'
        digest = hashlib.sha256()
        size = 0
        with discovery.open_anonymous(uri) as response, archive.open('wb') as out:
            while chunk := response.read(1024 * 1024):
                size += len(chunk)
                if size > discovery.MAX_ARCHIVE:
                    raise ValueError('Archive size limit')
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest() != expected_hash:
            raise ValueError('Archive changed between discovery and inspection')
        with zipfile.ZipFile(archive) as bundle:
            entries = [x for x in bundle.infolist() if re.fullmatch(r'packages/azuremonitoragent_[0-9.]+-[0-9]+_x86_64\.deb', x.filename)]
            if len(entries) != 1 or entries[0].file_size > discovery.MAX_ARCHIVE:
                raise ValueError('Unexpected bundled native package layout')
            entry = entries[0]
            deb = Path(folder) / 'native.deb'
            nested = hashlib.sha256()
            with bundle.open(entry) as source, deb.open('wb') as out:
                while chunk := source.read(1024 * 1024):
                    nested.update(chunk)
                    out.write(chunk)
            version = subprocess.check_output(['dpkg-deb', '--field', str(deb), 'Version'], text=True).strip()
            identifier = Path(entry.filename).name
            if identifier != f'azuremonitoragent_{version}_x86_64.deb':
                raise ValueError('Native package metadata/filename disagree')
            return version, identifier, nested.hexdigest()


def propose(metadata, agent, version, uri, digest, source, extension=None, identifier=None, nested=None, published_tags=None):
    result = copy.deepcopy(metadata)
    old = metadata['agents'][agent]
    item = result['agents'][agent]
    if not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('Malformed archive digest')
    text = replace_once(source, f'version = "{old["upstreamVersion"]}";', f'version = "{version}";')
    text = replace_once(text, old['archiveSha256'], digest)
    if agent == 'azure-monitor-agent':
        text = replace_once(text, old['archiveUrl'], uri)
        text = replace_once(text, f'handlerVersion = "{old["extensionVersion"]}";', f'handlerVersion = "{extension}";')
        text = replace_once(text, old['nestedPackageSha256'], nested)
        item.update(extensionVersion=extension, packageIdentifier=identifier, nestedPackageSha256=nested)
    else:
        item['packageIdentifier'] = f'mdatp_{version}_amd64.deb'
    item['priorRuntimeEvidence'] = {k: old[k] for k in ['upstreamVersion', 'testedStatus', 'evidenceLevel', 'evidenceDate', 'limitations', 'runtimeEvidence'] if k in old}
    item['runtimeEvidence'] = {'status': 'Not runtime tested for this proposed upstream tuple; previous runtime observations are historical only'}
    item['limitations'] = ['Prior-tuple limitations, not retested for this proposal: ' + ' '.join(old['limitations'])]
    tags = subprocess.check_output(['git', 'tag', '--list'], cwd=ROOT).decode().splitlines() if published_tags is None else published_tags
    published = [int(release.TAG.fullmatch(t)[3]) for t in tags if release.TAG.fullmatch(t) and release.TAG.fullmatch(t).group(1, 2) == (agent, version)]
    revision = max(old['packagingRevision'], max(published, default=0) + 1) if version == old['upstreamVersion'] else 1
    item.update(upstreamVersion=version, archiveUrl=uri, archiveSha256=digest,
                packagingRevision=revision,
                testedStatus='Not runtime tested for this proposed upstream tuple',
                evidenceLevel='Acquisition/provenance proposal only; full CI and licensed runtime review required',
                evidenceDate=datetime.now(timezone.utc).date().isoformat())
    warning = 'Previous runtime evidence does not establish this new upstream tuple or lifecycle.'
    if warning not in item['limitations']:
        item['limitations'].append(warning)
    tag = release.tag_for(agent, item)
    entry = (f'### {tag}\n\n'
             f'- Propose upstream `{version}` with project-computed archive SHA256 `{digest}` after two explicitly listed downloads agreed.\n'
             '- Not publisher-authenticated; human licence/provenance, CI, lifecycle and actual protection review required before merge/release.\n'
             '- Prior runtime evidence is not transferred to the proposed version. Keep both agents default off and test rollback separately.\n\n')
    return result, text, entry


def main():
    if os.environ.get('GITHUB_ACTIONS') != 'true' or os.environ.get('GITHUB_REPOSITORY') != release.REPO or os.environ.get('GITHUB_REF') != 'refs/heads/main':
        raise SystemExit('Live proposal generation is restricted to this repository hosted main')
    metadata = release.validate()
    observed = json.loads((ROOT / 'docs/upstream-observed.json').read_text())
    ama = observed['ama']
    archives = ama['archives']
    if len(archives) != 2 or len({x['sha256ComputedByUs'] for x in archives}) != 1:
        raise ValueError('Two agreeing AMA archive observations required')
    for x in archives:
        discovery.validate_publisher_uri(x['uri'], ama['version'] + '.zip')
    mde_indexes = [release.mdatp_records(index) for index in metadata['mdatpIndexes']]
    latest = [max(index, key=lambda x: tuple(map(int, x.split('.')))) for index in mde_indexes]
    if len(set(latest)) != 1:
        raise ValueError('MDE distribution feeds disagree on newest version')
    files = {}
    entries = []
    old_ama = metadata['agents']['azure-monitor-agent']
    if discovery.version_key(ama['version']) > discovery.version_key(old_ama['extensionVersion']):
        digest = archives[0]['sha256ComputedByUs']
        version, identifier, nested = inspect_ama(archives[0]['uri'], digest)
        path = release.recipe_path('azure-monitor-agent')
        metadata, files[path], entry = propose(metadata, 'azure-monitor-agent', version, archives[0]['uri'], digest, path.read_text(), ama['version'], identifier, nested)
        entries.append(('azure-monitor-agent', entry))
    elif ama['version'] == old_ama['extensionVersion'] and archives[0]['sha256ComputedByUs'] != old_ama['archiveSha256']:
        raise ValueError('Same AMA version changed hash; stop rather than bless it')
    old_mde = metadata['agents']['mdatp']
    if tuple(map(int, latest[0].split('.'))) > tuple(map(int, old_mde['upstreamVersion'].split('.'))):
        candidates = [index[latest[0]] for index in mde_indexes]
        if len({x['indexSha256'] for x in candidates}) != 1:
            raise ValueError('MDE indexes disagree on hash')
        digest = candidates[0]['indexSha256']
        if any(discovery.hash_archive(x['uri']) != digest for x in candidates):
            raise ValueError('MDE streamed bytes disagree with each other/index')
        path = ROOT / 'pkgs/mdatp.nix'
        metadata, files[path], entry = propose(metadata, 'mdatp', latest[0], candidates[0]['uri'], digest, path.read_text())
        entries.append(('mdatp', entry))
    else:
        candidates = [index[old_mde['upstreamVersion']] for index in mde_indexes]
        if any(x['indexSha256'] != old_mde['archiveSha256'] for x in candidates):
            raise ValueError('Same MDE version changed hash; require manual investigation')
    changelog = (ROOT / 'CHANGELOG.md').read_text()
    for agent, entry in entries:
        heading = f'## {agent}\n\n'
        changelog = replace_once(changelog, heading, heading + entry)
    if entries:
        files[ROOT / 'release/agents.json'] = json.dumps(metadata, indent=2) + '\n'
        files[ROOT / 'CHANGELOG.md'] = changelog
        for path, text in files.items():
            path.write_text(text)
        release.validate()
    tags = [release.tag_for(agent, metadata['agents'][agent]) for agent, _ in entries]
    body = '# Upstream package proposal — human review required\n\n'
    body += 'Proposes package version/hash, bundled AMA identity/hash when relevant, release metadata and per-agent changelog entries; never auto-merge or deploy.\n\n'
    body += 'Candidate tags: ' + (', '.join(f'`{tag}`' for tag in tags) or 'none; observations unchanged') + '\n\n'
    body += metadata['hashProvenance'] + '\n\n'
    body += 'New tuples are not runtime tested: review terms/notices, native integrity, complete CI and licensed cold-boot/DCR/update/rollback/coverage evidence; first actual publication remains separately gated.\n'
    (Path(os.environ['RUNNER_TEMP']) / 'upstream-review.md').write_text(body)
    print(body)


if __name__ == '__main__':
    main()
