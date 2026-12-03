"""Metadata only. No binary acquisition, Azure credentials, repinning or release."""
import gzip
import json
from pathlib import Path
import urllib.request


def read(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


index = gzip.decompress(read('https://packages.microsoft.com/ubuntu/24.04/prod/dists/noble/main/binary-amd64/Packages.gz')).decode()
versions = []
for stanza in index.split('\n\n'):
    fields = dict(line.split(': ', 1) for line in stanza.splitlines() if ': ' in line and not line.startswith(' '))
    if fields.get('Package') == 'mdatp':
        versions.append(fields['Version'])
if not versions:
    raise SystemExit('No MDE versions found; refuse empty discovery')
latest = max(versions, key=lambda version: tuple(int(v) for v in version.split('.')))
wrapper = read('https://raw.githubusercontent.com/Azure/azure-linux-extensions/master/AzureMonitorAgent/agent.version').decode().strip()
Path('docs/upstream-observed.json').write_text(json.dumps({
    'mdatpRepositoryVersion': latest,
    'amaOpenWrapperVersionSignalOnly': wrapper,
    'amaFullVersion': 'Requires authoritative Azure publisher manifest; wrapper source is not an authoritative full-agent feed',
}, indent=2) + '\n')
