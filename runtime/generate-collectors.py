"""Independent, deliberately narrow DCR-to-config generator.
Changed from research prototype: removed private host restriction for community use.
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

CONFIG = pathlib.Path("/etc/opt/microsoft/azuremonitoragent")


def generate(counters, port, compute):
    port = int(port)
    assert 1 <= port <= 65535
    tags = {"microsoft.subscriptionId": compute["subscriptionId"], "microsoft.resourceGroupName": compute["resourceGroupName"], "microsoft.regionName": compute["location"], "microsoft.resourceId": compute["resourceId"]}
    toml = '[agent]\n  interval="10s"\n  flush_interval="10s"\n  round_interval=true\n  quiet=true\n\n[global_tags]\n'
    toml += "".join(f"{json.dumps(k)}={json.dumps(v)}\n" for k, v in tags.items())
    for counter in counters:
        assert counter["displayName"] == "% Processor Time", "This narrow prototype does not implement other counter mappings"
        assert counter["sink"] == ["mdsd"]
        assert re.fullmatch(r"[0-9]+s", counter["interval"])
        seconds = int(counter["interval"][:-1])
        assert 2 <= seconds <= 86400
        for config_id in counter["configurationId"]:
            assert re.fullmatch(r"dcr-[0-9a-f]+", config_id)
            toml += f'''\n[[inputs.cpu]]
  fieldpass=["usage_active"]
  report_active=true
  interval="{seconds // 2}s"
  [inputs.cpu.tags]
    configurationId={json.dumps(config_id)}
[[processors.rename]]
  namepass=["cpu_mdsd_la_perf"]
  [[processors.rename.replace]]
    field="usage_active"
    dest="% Processor Time"
[[aggregators.basicstats]]
  namepass=["cpu_mdsd_la_perf"]
  period="{seconds}s"
  drop_original=true
  fieldpass=["% Processor Time"]
  stats=["mean","max","min","sum","count"]
'''
    toml += '''\n[[outputs.socket_writer]]
  namepass=["cpu_mdsd_la_perf"]
  data_format="influx"
  address="unix:///run/azuremonitoragent/default_influx.socket"
'''
    rsyslog = f'''global(workDirectory="/var/opt/microsoft/azuremonitoragent/rsyslog")
module(load="imjournal" StateFile="journal.state" PersistStateInterval="100")
if ($syslogfacility-text == "user" or $syslogfacility-text == "daemon") then {{
  action(type="omfwd" Target="127.0.0.1" Port="{port}" Protocol="tcp"
         Template="RSYSLOG_TraditionalForwardFormat" action.resumeRetryCount="-1"
         queue.type="LinkedList" queue.size="10000")
}}
'''
    return toml, rsyslog


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Refresh only changed local DCR-derived configs; never restart closed agent binaries")
    args = parser.parse_args()
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request("http://169.254.169.254/metadata/instance/compute?api-version=2021-02-01", headers={"Metadata": "true"})
    compute = json.load(opener.open(req, timeout=10))
    counters = json.loads((CONFIG / "config-cache/metricCounters.json").read_text())
    port = (CONFIG / "config-cache/syslog.port").read_text().strip()
    telegraf, rsyslog = generate(counters, port, compute)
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
            subprocess.run(["systemctl", "try-restart", "azuremonitor-perf-spike", "azuremonitor-journal-spike"], check=True)
    print(json.dumps({"changed": changed, "counterMappings": [x["displayName"] for x in counters], "syslogPortReadFromCache": True, "metadataTagsFromActualImds": True}))


if __name__ == "__main__":
    main()
