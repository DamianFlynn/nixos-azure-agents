"""Anonymous publisher discovery; no Azure credentials, binary files or repinning.

Archive hashes are computed by us at discovery time, NOT publisher-authenticated.
Only the newest Plugins/Plugin version explicitly listed in agreeing manifests
is eligible; cached/unlisted/internal versions are never fetched.
"""
from datetime import datetime, timezone
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_ID = 'bab0cbee-153b-ca2c-b8ec-eea35f48a1e8'
MAX_MANIFEST = 4 * 1024 * 1024
MAX_ARCHIVE = 2 * 1024 * 1024 * 1024
HASH_PROVENANCE = 'Computed by us at discovery time; not publisher-authenticated; trust on first use'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def open_anonymous(url):
    # No bearer token, netrc, Azure context or redirect to another origin.
    return urllib.request.build_opener(
        urllib.request.ProxyHandler({}), NoRedirect()).open(url, timeout=120)


def read(url, limit=MAX_MANIFEST):
    with open_anonymous(url) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError('Response exceeds discovery limit')
    return data


def version_key(version):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version):
        raise ValueError('Unexpected publisher version')
    return tuple(map(int, version.split('.')))


def validate_publisher_uri(uri, filename):
    value = urllib.parse.urlsplit(uri)
    if (value.scheme != 'https' or value.username or value.password or value.port
            or value.query or value.fragment
            or not re.fullmatch(r'umsa[a-z0-9]+\.blob\.core\.windows\.net', value.hostname or '')
            or value.path != f'/{PACKAGE_ID}/{PACKAGE_ID}_{filename}'):
        raise ValueError('Unexpected publisher URI; no credentials or guessed hosts allowed')
    return uri


def parse_manifest(data):
    # Forbid XML entities/DTD, including in otherwise parseable XML. No expansion.
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise ValueError('DTD/entities forbidden')
    root = ET.fromstring(data)
    if root.tag != 'PluginVersionManifest':
        raise ValueError('Unexpected publisher manifest root')
    versions = {}
    # Deliberately excludes InternalPlugins and any other cached/history source.
    for plugin in root.findall('./Plugins/Plugin'):
        version = plugin.findtext('Version', '').strip()
        version_key(version)
        if version in versions:
            raise ValueError('Duplicate publisher version')
        uris = [validate_publisher_uri(node.text.strip(), version + '.zip')
                for node in plugin.findall('./Uris/Uri') if node.text]
        if len(set(urllib.parse.urlsplit(uri).hostname for uri in uris)) < 2:
            raise ValueError('At least two explicit archive mirrors required')
        versions[version] = list(dict.fromkeys(uris))
    if not versions:
        raise ValueError('No published agent versions')
    return versions


def hash_archive(uri):
    digest = hashlib.sha256()
    count = 0
    with open_anonymous(uri) as response:
        while chunk := response.read(1024 * 1024):
            count += len(chunk)
            if count > MAX_ARCHIVE:
                raise ValueError('Archive exceeds discovery limit')
            digest.update(chunk)
    if not count:
        raise ValueError('Empty publisher archive')
    return digest.hexdigest()


def discover_ama(manifest_urls, fetch=read, hash_url=hash_archive, now=None):
    if len(set(manifest_urls)) < 3:
        raise ValueError('Require all three seeded manifest mirrors')
    manifests = []
    for uri in manifest_urls:
        validate_publisher_uri(uri, 'manifest.xml')
        manifests.append(fetch(uri))
    digests = [hashlib.sha256(data).hexdigest() for data in manifests]
    if len(set(digests)) != 1:
        raise ValueError('Publisher manifest mirrors disagree; stop for human review')
    versions = parse_manifest(manifests[0])
    latest = max(versions, key=version_key)
    # These are actual complete URIs from that version's manifest entry. Never
    # construct a host or probe a version by interpolating a filename.
    selected = []
    hosts = set()
    for uri in versions[latest]:
        host = urllib.parse.urlsplit(uri).hostname
        if host not in hosts:
            selected.append(uri)
            hosts.add(host)
        if len(selected) == 2:
            break
    archives = [{'uri': uri, 'sha256ComputedByUs': hash_url(uri)} for uri in selected]
    if len({archive['sha256ComputedByUs'] for archive in archives}) != 1:
        raise ValueError('Publisher archive mirrors disagree; stop for human review')
    return {
        'version': latest,
        'manifestUrls': manifest_urls,
        'manifestSha256ComputedByUs': digests[0],
        'archives': archives,
        'archiveHashProvenance': HASH_PROVENANCE,
        'discoveredAt': now or datetime.now(timezone.utc).isoformat(),
    }


def discover_mdatp():
    index = gzip.decompress(read('https://packages.microsoft.com/ubuntu/24.04/prod/dists/noble/main/binary-amd64/Packages.gz', 32 * 1024 * 1024)).decode()
    versions = []
    for stanza in index.split('\n\n'):
        fields = dict(line.split(': ', 1) for line in stanza.splitlines()
                      if ': ' in line and not line.startswith(' '))
        if fields.get('Package') == 'mdatp':
            versions.append(fields['Version'])
    if not versions:
        raise ValueError('No MDE repository versions found')
    return max(versions, key=lambda version: tuple(int(v) for v in version.split('.')))


def write_observation(path, observation):
    # Preserve the recorded discovery time for identical findings: weekly runs
    # must not create timestamp-only update PRs or hide a real source/hash change.
    if path.exists():
        previous = json.loads(path.read_text())
        if 'ama' in previous:
            old = dict(previous['ama'])
            new = dict(observation['ama'])
            old.pop('discoveredAt', None)
            new.pop('discoveredAt', None)
            if old == new:
                observation['ama']['discoveredAt'] = previous['ama']['discoveredAt']
    path.write_text(json.dumps(observation, indent=2) + '\n')


def main():
    # Real binary streams only on the approved disposable hosted runner.
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise SystemExit('Live archive discovery is restricted to hosted Actions; use unit tests locally')
    manifests = json.loads((ROOT / 'tools/ama-publisher-manifests.json').read_text())
    observation = {'ama': discover_ama(manifests), 'mdatpRepositoryVersion': discover_mdatp()}
    target = ROOT / 'docs/upstream-observed.json'
    write_observation(target, observation)
    # Metadata only, safe for hosted logs; never archive bytes.
    print(target.read_text(), end='')
    body = ('# Upstream discovery: human review required\n\n'
            'No package pins changed; do not auto-merge. Hashes below are computed by us at discovery time, '
            'not publisher-authenticated (trust on first use). All manifest mirrors and two explicit '
            'archive mirrors agreed. Review provenance/signatures, licence/notices, expiry, inventory/hooks, '
            'CI and licensed Azure reboot/DCR/update/rollback/coverage evidence before repinning.\n\n'
            '```json\n' + target.read_text() + '```\n')
    (Path(os.environ['RUNNER_TEMP']) / 'upstream-review.md').write_text(body)


if __name__ == '__main__':
    main()
