#!/usr/bin/env python3
"""Source-only releases: pure validation/rendering, hosted-only live preflight."""
import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.parse

ROOT = Path(__file__).resolve().parents[1]
REPO = "DamianFlynn/nixos-azure-agents"
REPO_ID = 1482179458
AGENTS = ("azure-monitor-agent", "mdatp")
TAG = re.compile(r"^(azure-monitor-agent|mdatp)-(\d+(?:\.\d+){2}(?:-\d+)?)-r([1-9]\d*)$")
spec = importlib.util.spec_from_file_location("discovery", ROOT / "tools/discover-upstream.py")
discovery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(discovery)


def load_metadata():
    return json.loads((ROOT / "release/agents.json").read_text())


def recipe_path(agent):
    return ROOT / ('pkgs/ama-sources.nix' if agent == 'azure-monitor-agent' else 'pkgs/mdatp.nix')


def recipe_source(agent):
    source = recipe_path(agent).read_text()
    return re.search(r'(?s)stable = \{(.*?)\n  \};', source)[1] if agent == 'azure-monitor-agent' else source


def tag_for(agent, item):
    tag = f"{agent}-{item['upstreamVersion']}-r{item['packagingRevision']}"
    match = TAG.fullmatch(tag)
    if not match or agent not in AGENTS or type(item['packagingRevision']) is not int:
        raise ValueError("Invalid upstream version / positive packaging revision")
    return tag


def tag_key(tag):
    match = TAG.fullmatch(tag)
    if not match:
        raise ValueError("Invalid release tag")
    return (match[1], tuple(int(x) for x in re.split(r"[.-]", match[2])), int(match[3]))


def changelog_section(tag, text=None):
    text = (ROOT / "CHANGELOG.md").read_text() if text is None else text
    match = re.search(r"(?ms)^### " + re.escape(tag) + r"\s*\n(.*?)(?=^#{1,3} |\Z)", text)
    if not match or not match[1].strip():
        raise ValueError("Missing versioned changelog entry: " + tag)
    return match[1].strip()


def validate(metadata=None, ref=None):
    metadata = load_metadata() if metadata is None else metadata
    if metadata.get('schemaVersion') != 1 or type(metadata.get('publicationEnabled')) is not bool or set(metadata.get('agents', {})) != set(AGENTS):
        raise ValueError('Unsupported release schema/agents or non-boolean publication gate')
    for agent in AGENTS:
        item = metadata['agents'][agent]
        tag_for(agent, item)
        source = recipe_source(agent)
        version = re.search(r'\bversion = "([^"]+)";', source)[1]
        hash_field = 'archiveHash' if agent == 'azure-monitor-agent' else 'sha256'
        digest = re.search(r'\b' + hash_field + r' = "([0-9a-f]{64})";', source)[1]
        if version != item['upstreamVersion'] or digest != item['archiveSha256']:
            raise ValueError("Metadata/package version or archive hash mismatch: " + agent)
        url = re.search(r'\burl = "([^"]+)";', source)[1].replace('${version}', version)
        if url != item['archiveUrl']:
            raise ValueError("Metadata/package URL mismatch: " + agent)
        expected_identifier = f'azuremonitoragent_{version}_x86_64.deb' if agent == 'azure-monitor-agent' else f'mdatp_{version}_amd64.deb'
        if item['packageIdentifier'] != expected_identifier:
            raise ValueError('Native package identifier mismatch')
        if agent == 'azure-monitor-agent' and (item['nestedPackageSha256'] not in source or f'handlerVersion = "{item["extensionVersion"]}";' not in source):
            raise ValueError("AMA bundled package identity/hash or extension mismatch")
        changelog_section(tag_for(agent, item))
    # A packaging/runtime change after a published point requires a new revision.
    tags = subprocess.check_output(['git', 'tag', '--list'], cwd=ROOT).decode().splitlines()
    for agent in AGENTS:
        item = metadata['agents'][agent]
        same = [t for t in tags if TAG.fullmatch(t) and TAG.fullmatch(t).group(1, 2) == (agent, item['upstreamVersion'])]
        if same:
            latest = max(same, key=tag_key)
            paths = [f'pkgs/{agent}.nix', 'modules', 'flake.nix', 'flake.lock']
            if agent == 'azure-monitor-agent':
                paths += ['pkgs/ama-sources.nix', 'runtime/bootstrap-ama.sh', 'runtime/generate-collectors.py', 'runtime/ama-prerequisites.py']
            else:
                paths += ['pkgs/mdatp-native.nix', 'runtime/mdatp-native-layout.sh']
            changed = subprocess.check_output(['git', 'diff', '--name-only', latest, 'HEAD', '--', *paths], cwd=ROOT)
            if changed and item['packagingRevision'] <= int(TAG.fullmatch(latest)[3]):
                raise ValueError('Packaging/runtime changed without revision bump: ' + agent)
    ref = os.environ.get('GITHUB_REF', '') if ref is None else ref
    if ref.startswith('refs/tags/'):
        tag = ref.removeprefix('refs/tags/')
        match = TAG.fullmatch(tag)
        if not match or tag != tag_for(match[1], metadata['agents'][match[1]]):
            raise ValueError("Tag does not match the named package's exact upstream version/revision")
    return metadata


def mdatp_records(index, fetch=discovery.read):
    raw = gzip.decompress(fetch(index['index'], 32 * 1024 * 1024))
    if len(raw) > 128 * 1024 * 1024:
        raise ValueError("Package index too large")
    records = {}
    for stanza in raw.decode().split('\n\n'):
        fields = dict(line.split(': ', 1) for line in stanza.splitlines() if ': ' in line and not line.startswith(' '))
        if fields.get('Package') != 'mdatp' or fields.get('Architecture') != 'amd64':
            continue
        version = fields['Version']
        if not re.fullmatch(r'\d+\.\d+\.\d+', version):
            raise ValueError("Unexpected MDE version")
        filename = fields['Filename']
        # Microsoft's older Jammy entries use .amd64, newer entries _amd64.
        # Read the listed Filename, never manufacture or probe a substituted URL.
        expected = [f'pool/main/m/mdatp/mdatp_{version}{suffix}amd64.deb' for suffix in ['_', '.']]
        if filename not in expected:
            raise ValueError('MDE version/filename mismatch')
        if not re.fullmatch(r'pool/main/m/mdatp/mdatp_[0-9.]+[_.]amd64\.deb', filename):
            raise ValueError("Unlisted/unsafe MDE archive path")
        digest = fields['SHA256']
        if not re.fullmatch(r'[0-9a-f]{64}', digest):
            raise ValueError("Malformed index hash")
        if version in records:
            raise ValueError("Duplicate MDE version")
        records[version] = {'uri': urllib.parse.urljoin(index['base'], filename), 'indexSha256': digest}
    if not records:
        raise ValueError("No MDE entries")
    return records


def verify_payloads(metadata, fetch=discovery.read, hash_url=discovery.hash_archive):
    urls = json.loads((ROOT / 'tools/ama-publisher-manifests.json').read_text())
    manifests = [fetch(url) for url in urls]
    if len(urls) < 3 or len({hashlib.sha256(x).hexdigest() for x in manifests}) != 1:
        raise ValueError("AMA manifest mirrors disagree")
    ama = metadata['agents']['azure-monitor-agent']
    listed = discovery.parse_manifest(manifests[0])[ama['extensionVersion']]
    if ama['archiveUrl'] not in listed:
        raise ValueError("Pinned AMA archive no longer listed")
    selected = []
    for uri in listed:
        if urllib.parse.urlsplit(uri).hostname not in {urllib.parse.urlsplit(x).hostname for x in selected}:
            selected.append(uri)
        if len(selected) == 2:
            break
    mde = metadata['agents']['mdatp']
    indexes = metadata['mdatpIndexes']
    if len(indexes) != 2 or len({x['index'] for x in indexes}) != 2 or len({x['base'] for x in indexes}) != 2:
        raise ValueError("Two distinct listed MDE distribution feeds required")
    entries = [mdatp_records(index, fetch)[mde['upstreamVersion']] for index in indexes]
    if any(x['indexSha256'] != mde['archiveSha256'] for x in entries) or mde['archiveUrl'] not in [x['uri'] for x in entries]:
        raise ValueError("Pinned MDE archive/index mismatch")
    result = {}
    for agent, candidates in [('azure-monitor-agent', selected), ('mdatp', [x['uri'] for x in entries])]:
        if len(set(candidates)) != 2:
            raise ValueError("Two distinct listed archives required")
        checked = [{'uri': uri, 'sha256ComputedByProject': hash_url(uri)} for uri in candidates]
        if any(x['sha256ComputedByProject'] != metadata['agents'][agent]['archiveSha256'] for x in checked):
            raise ValueError("Archive hash mismatch: " + agent)
        result[agent] = checked
    return result


def api(path):
    route = f'repos/{REPO}' + (f'/{path}' if path else '')
    return json.loads(subprocess.check_output(['gh', 'api', route]))


def ci_evidence(sha, request=api):
    runs = request(f'actions/workflows/ci.yml/runs?event=push&branch=main&head_sha={sha}&per_page=100')['workflow_runs']
    runs = [r for r in runs if r['head_sha'] == sha and r['event'] == 'push' and r['head_branch'] == 'main']
    if not runs:
        raise ValueError("No main CI run for this exact commit")
    latest = max(runs, key=lambda x: x['id'])
    if latest['status'] != 'completed' or latest['conclusion'] != 'success':
        raise ValueError("Latest CI is not green on this exact main commit")
    jobs = request(f"actions/runs/{latest['id']}/jobs?per_page=100")['jobs']
    if not all(any(j['name'] == name and j['conclusion'] == 'success' for j in jobs) for name in ['source', 'check', 'consumer']):
        raise ValueError("Required source/package/anonymous-consumer jobs did not all pass")
    return {'runId': latest['id'], 'url': latest['html_url'], 'completedAt': latest['updated_at'], 'conclusion': 'success'}


def check_revision(metadata, tag, tags=None):
    tags = subprocess.check_output(['git', 'tag', '--list'], cwd=ROOT).decode().splitlines() if tags is None else tags
    if tag in tags:
        raise ValueError("Tag already exists; tags are never moved or deleted")
    agent, version, revision = TAG.fullmatch(tag).groups()
    same = [int(TAG.fullmatch(t)[3]) for t in tags if TAG.fullmatch(t) and TAG.fullmatch(t).group(1, 2) == (agent, version)]
    if int(revision) != max(same, default=0) + 1:
        raise ValueError("Packaging revision must be the next unused integer, or r1 for new upstream")


def build_manifest(metadata, agent, sha, ci, verification, now=None):
    item = metadata['agents'][agent]
    tag = tag_for(agent, item)
    return {'schemaVersion': 1, 'repository': REPO, 'tag': tag, 'releasedAgent': agent,
            'sourceRevision': sha, 'generatedAt': now or datetime.now(timezone.utc).isoformat(),
            'hashProvenance': metadata['hashProvenance'], 'publicationEnabled': metadata['publicationEnabled'],
            'publicationGate': metadata['publicationGate'], 'agents': metadata['agents'],
            'nixpkgs': json.loads((ROOT / 'flake.lock').read_text())['nodes']['nixpkgs']['locked'],
            'ciEvidence': ci, 'archiveReverification': verification,
            'changes': changelog_section(tag), 'pin': f'github:{REPO}/{tag}',
            'scope': 'Each per-agent tag pins the entire flake, including every agent listed here; source only, no vendor assets.'}


def render_notes(manifest):
    m = manifest
    lines = [f"# {m['tag']}", '',
             '**DRY RUN — no tag or release created.**' if m.get('dryRun') else 'Maintainer-triggered source release.', '',
             '> Unofficial community integration; not Microsoft-supported or endorsed.',
             '> Read the Defender evidence row: onboarding/on-demand scans do not establish reliable real-time protection.', '',
             m['scope'], '', f"Source commit: `{m['sourceRevision']}`", '', '## Changes', '', m['changes'], '',
             '## Every agent at this source commit', '',
             '| Agent | Upstream / package identifier | Packaging revision | Archive SHA256 (computed by this project) | Tested status / evidence / date | Known limitations |',
             '|---|---|---|---|---|---|']
    for agent, item in m['agents'].items():
        upstream = item['upstreamVersion'] + (f"; extension {item['extensionVersion']}" if 'extensionVersion' in item else '')
        lines.append(f"| {agent} | `{upstream}` / `{item['packageIdentifier']}` | r{item['packagingRevision']} | `{item['archiveSha256']}` | {item['testedStatus']}; {item['evidenceLevel']}; {item['evidenceDate']} | {' '.join(item['limitations'])} |")
    lines += ['', m['hashProvenance'], 'MDE mirrors are two official distribution feeds within the same vendor trust domain, not independent signatures.', '',
              '## Runtime evidence scope and compatibility footprint', '',
              'Local success does not mean protected; cloud EDR freshness and Azure-resource correlation need separate validation. FHS Defender is diagnostics only.', '',
              '```json', json.dumps({agent: item.get('runtimeEvidence', {'status': 'Not recorded'}) for agent, item in m['agents'].items()}, indent=2), '```', '',
              '## Build baseline and source pin', '', '```json', json.dumps(m['nixpkgs'], indent=2), '```', '', '```nix',
              f'inputs.azure-agents.url = "{m["pin"]}";', 'inputs.azure-agents.inputs.nixpkgs.follows = "nixpkgs";', '```', '',
              'Commit the resulting consumer lock file. A tag names the whole flake; following consumer nixpkgs means the consumer baseline can differ from this table.', '',
              '## Upgrade notes', '']
    lines += [f"- **{agent}:** {item['upgradeNotes']}" for agent, item in m['agents'].items()]
    lines += ['', f"Packaging/VM/anonymous consumer CI: {m['ciEvidence']['url']} ({m['ciEvidence']['completedAt']}).",
              'CI is not live ingestion, cold-boot lifecycle or real-time protection evidence. Historical runtime evidence dates do not silently advance with a new package.', '',
              'No vendor binaries, archives, caches, closures or images are release assets; only source and release-manifest.json.', '']
    return '\n'.join(lines)


def prepare(args):
    if os.environ.get('GITHUB_ACTIONS') != 'true' or os.environ.get('GITHUB_REPOSITORY') != REPO or os.environ.get('GITHUB_REF') != 'refs/heads/main':
        raise ValueError("Live release preflight is restricted to this repository's hosted main workflow")
    metadata = validate()
    agent = args.agent
    if args.expected_version != metadata['agents'][agent]['upstreamVersion']:
        raise ValueError("Expected version does not match the package")
    if not args.dry_run and not metadata['publicationEnabled']:
        raise ValueError(metadata['publicationGate'])
    sha = os.environ['GITHUB_SHA']
    if api('')['id'] != REPO_ID or api('git/ref/heads/main')['object']['sha'] != sha:
        raise ValueError("Repository identity/main changed")
    permission = api(f"collaborators/{os.environ['GITHUB_ACTOR']}/permission")['permission']
    if permission not in ['admin', 'maintain', 'write']:
        raise ValueError("Maintainer sign-off required")
    tag = tag_for(agent, metadata['agents'][agent])
    rulesets = api('rulesets?per_page=100')
    immutable = [r for r in rulesets if r['name'] == 'immutable-agent-release-tags' and r['enforcement'] == 'active' and r['target'] == 'tag']
    if len(immutable) != 1:
        raise ValueError('Active immutable agent-tag ruleset required')
    rule = api(f"rulesets/{immutable[0]['id']}")
    expected_refs = {'refs/tags/azure-monitor-agent-*', 'refs/tags/mdatp-*'}
    if rule.get('bypass_actors') or not {'update', 'deletion'} <= {r['type'] for r in rule['rules']} or not expected_refs <= set(rule['conditions']['ref_name']['include']):
        raise ValueError('Tag update/deletion must be forbidden without bypass')
    remote_tags = [x['ref'].removeprefix('refs/tags/') for x in api('git/matching-refs/tags/')]
    check_revision(metadata, tag, remote_tags)
    ci = ci_evidence(sha)
    verification = verify_payloads(metadata)
    if api('git/ref/heads/main')['object']['sha'] != sha:
        raise ValueError("Main moved during verification")
    manifest = build_manifest(metadata, agent, sha, ci, verification)
    manifest.update(dryRun=args.dry_run, signedOffBy=os.environ['GITHUB_ACTOR'])
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'release-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (out / 'release-notes.md').write_text(render_notes(manifest))
    with open(os.environ['GITHUB_OUTPUT'], 'a') as stream:
        stream.write(f'tag={tag}\n')
    print(tag, 'dry run' if args.dry_run else 'signed-off preflight')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('validate')
    p = commands.add_parser('prepare')
    p.add_argument('--agent', choices=AGENTS, required=True)
    p.add_argument('--expected-version', required=True)
    p.add_argument('--dry-run', action='store_true')
    p.add_argument('--output', required=True)
    args = parser.parse_args()
    if args.command == 'validate':
        validate()
        print('Package versions/hashes, release entries and tag contract agree')
    else:
        prepare(args)


if __name__ == '__main__':
    main()
