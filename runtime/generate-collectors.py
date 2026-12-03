"""Independent, deliberately narrow DCR-to-config generator for this spike.
References in unmodified AMA 1.46.1:
- telegraf_utils/telegraf_name_map.py:34 (% Processor Time -> usage_active)
- telegraf_config_handler.py:170-372 (DCR tags, rename, aggregation, interval)
- telegraf_config_handler.py:414-462 (agent/global tags/Influx socket output)
- agent.py:135-138,1898-1912 (dynamic syslog marker/port and watcher intent)
Never invokes the extension installer, changes OS identity or edits the DCR.
"""
import argparse
import json
import hashlib
import subprocess
import pathlib
import re
import urllib.request
import urllib.error
import sys

CONFIG = pathlib.Path("/etc/opt/microsoft/azuremonitoragent")


# Subset of upstream telegraf_name_map.py:34,83-85,116. Percentage gauges
# avoid pretending byte-valued inputs are MiB. No unsupported mapping is guessed.
MAPPINGS = {
    '% Processor Time': ('cpu', 'usage_active', 'cpu'),
    '% Available Memory': ('mem', 'available_percent', 'memory'),
    '% Used Memory': ('mem', 'used_percent', 'memory'),
    '% Used Space': ('disk', 'used_percent', 'disk'),
}


def generate(counters, port, compute, sources=None, facilities=None):
    sources = set(sources if sources is not None else ['cpu', 'memory', 'disk', 'journal'])
    facilities = facilities if facilities is not None else ['user', 'daemon']
    assert sources <= {'cpu', 'memory', 'disk', 'journal'}
    assert facilities and set(facilities) <= {'kern','user','mail','daemon','auth','syslog','lpr','news','uucp','cron','authpriv','ftp',*[f'local{i}' for i in range(8)]}
    if 'journal' in sources:
        port = int(port)
        assert 1 <= port <= 65535, 'Invalid native syslog port'
    assert re.fullmatch(r'/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Compute/virtualMachines/[^/]+', compute['resourceId'], re.I), 'Expected genuine Azure VM IMDS resource identity'
    assert compute['resourceId'].rsplit('/', 1)[-1] == compute['name'], 'Inconsistent IMDS VM identity'
    tags = {"microsoft.subscriptionId": compute["subscriptionId"], "microsoft.resourceGroupName": compute["resourceGroupName"], "microsoft.regionName": compute["location"], "microsoft.resourceId": compute["resourceId"]}
    toml = '[agent]\n  interval="10s"\n  flush_interval="10s"\n  round_interval=true\n  quiet=true\n\n[global_tags]\n'
    toml += "".join(f"{json.dumps(k)}={json.dumps(v)}\n" for k, v in tags.items())
    groups = {}
    for counter in (counters if sources - {'journal'} else []):
        assert counter['displayName'] in MAPPINGS, 'Unsupported counter mapping; configure only documented percentage gauges'
        plugin, field, source = MAPPINGS[counter['displayName']]
        if source not in sources:
            continue
        assert counter["sink"] == ["mdsd"]
        assert re.fullmatch(r"[0-9]+s", counter["interval"])
        seconds = int(counter["interval"][:-1])
        assert 2 <= seconds <= 86400
        for config_id in counter["configurationId"]:
            assert re.fullmatch(r"dcr-[0-9a-f]+", config_id)
            for existing in groups:
                assert existing[:2] != (plugin, config_id) or existing[2] == seconds, 'Mixed intervals for one plugin/DCR are not implemented'
            groups.setdefault((plugin, config_id, seconds), {})[field] = counter['displayName']
    names = set()
    for (plugin, config_id, seconds), fields in sorted(groups.items()):
        name = plugin + '_mdsd_la_perf'
        names.add(name)
        toml += f'\n[[inputs.{plugin}]]\n  fieldpass={json.dumps(list(fields))}\n'
        if plugin == 'cpu':
            toml += '  report_active=true\n'
        if plugin == 'disk':
            # Telegraf runs in the HOST mount namespace via an external loader,
            # so '/' is the real root filesystem, never FHS tmpfs.
            toml += '  mount_points=["/"]\n  ignore_fs=[]\n'
        toml += f'  interval="{seconds // 2}s"\n  [inputs.{plugin}.tags]\n    configurationId={json.dumps(config_id)}\n'
        toml += f'[[processors.rename]]\n  namepass=["{name}"]\n'
        for field, display in fields.items():
            toml += f'  [[processors.rename.replace]]\n    field={json.dumps(field)}\n    dest={json.dumps(display)}\n'
        toml += f'''[[aggregators.basicstats]]
  namepass=["{name}"]
  period="{seconds}s"
  drop_original=true
  fieldpass={json.dumps(list(fields.values()))}
  stats=["mean","max","min","sum","count"]
  [aggregators.basicstats.tagpass]
    configurationId=[{json.dumps(config_id)}]
'''
    toml += '\n[[outputs.socket_writer]]\n  namepass=' + json.dumps(sorted(names)) + '''
  data_format="influx"
  address="unix:///run/azuremonitoragent/default_influx.socket"
'''
    predicate = ' or '.join(f'$syslogfacility-text == {json.dumps(facility)}' for facility in facilities)
    rsyslog = f'''global(workDirectory="/var/opt/microsoft/azuremonitoragent/rsyslog")
module(load="imjournal" StateFile="journal.state" PersistStateInterval="100")
if ({predicate}) then {{
  action(type="omfwd" Target="127.0.0.1" Port="{port}" Protocol="tcp"
         Template="RSYSLOG_TraditionalForwardFormat" action.resumeRetryCount="-1"
         queue.type="LinkedList" queue.size="10000")
}}
'''
    return toml, rsyslog if 'journal' in sources else '# Journal bridge disabled by module source selection\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Refresh only changed local DCR-derived configs; never restart closed agent binaries")
    parser.add_argument('--sources', nargs='+', choices=['cpu','memory','disk','journal'], default=['cpu','memory','disk','journal'])
    parser.add_argument('--facilities', nargs='+', default=['user','daemon'])
    args = parser.parse_args()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request("http://169.254.169.254/metadata/instance/compute?api-version=2021-02-01", headers={"Metadata": "true"})
    compute = json.load(opener.open(req, timeout=10))
    counters = json.loads((CONFIG / "config-cache/metricCounters.json").read_text()) if set(args.sources) - {'journal'} else []
    port = (CONFIG / "config-cache/syslog.port").read_text().strip() if 'journal' in args.sources else None
    telegraf, rsyslog = generate(counters, port, compute, args.sources, args.facilities)
    digest = hashlib.sha256((telegraf + rsyslog).encode()).hexdigest()
    receipt = CONFIG / "community-config.sha256"
    changed = not receipt.exists() or receipt.read_text().strip() != digest
    if changed:
        for name, value in [("telegraf.conf", telegraf), ("rsyslog.conf", rsyslog)]:
            target = CONFIG / name
            temp = target.with_suffix(".new")
            temp.write_text(value)
            temp.chmod(0o640)
            temp.replace(target)
        receipt.write_text(digest + "\n")
        if args.refresh:
            units = []
            if set(args.sources) - {'journal'}:
                units.append('azuremonitor-perf-spike')
            if 'journal' in args.sources:
                units.append('azuremonitor-journal-spike')
            subprocess.run(['systemctl', 'try-restart', *units], check=True)
    print(json.dumps({"changed": changed, "counterMappings": [x["displayName"] for x in counters], "syslogPortReadFromCache": 'journal' in args.sources, "metadataTagsFromActualImds": True}))


if __name__ == "__main__":
    try:
        main()
    except AssertionError as error:
        print('AMA bridge rejected unsupported configuration: ' + str(error), file=sys.stderr)
        sys.exit(78)
    except (OSError, ValueError, KeyError, urllib.error.URLError):
        print('AMA bridge unavailable: check native DCR cache, rule association and IMDS; no response body logged', file=sys.stderr)
        sys.exit(78)
