#!/bin/sh
# Independent unsupported NixOS launcher, NOT the Apache VM-extension installer.
# Vendor agent.py references: copies 359-411, environment 904-925/1179-1225.
# Upstream unit templates define core/launcher arguments; -d is omitted from
# mdsd only to keep foreground supervision in our own Type=simple unit.
set -eu
package=$1
payload=$2
client_id=$3
stage=${4:-core}
test "$(id -u)" = 0
printf '%s\n' "$client_id" | grep -Eq '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$' || exit 64
(cd "$payload"; sha256sum --check share/assembled-vendor.sha256)
if [ "$stage" = core ] || [ "$stage" = prepare ]; then
  # Reviewed DEB postinst:14-15 and 26-119 (account, writable trees, real DMI).
  getent group syslog >/dev/null || groupadd --system syslog
  id syslog >/dev/null 2>&1 || useradd --system --gid syslog --no-create-home --shell /run/current-system/sw/bin/nologin syslog
  install -d -m 0750 -o root -g syslog /etc/opt/microsoft/azuremonitoragent
  cp -an "$payload/share/vendor-deb-root/etc/opt/microsoft/azuremonitoragent/." /etc/opt/microsoft/azuremonitoragent/
  install -d -m 0750 -o syslog -g syslog /etc/opt/microsoft/azuremonitoragent/amacoreagent /etc/opt/microsoft/azuremonitoragent/config-cache /etc/opt/microsoft/azuremonitoragent/oms
  install -d -m 0750 -o syslog -g syslog /run/azuremonitoragent /var/opt/microsoft/azuremonitoragent /var/opt/microsoft/azuremonitoragent/log /var/opt/microsoft/azuremonitoragent/eh /var/opt/microsoft/azuremonitoragent/events
  chown -R syslog:syslog /var/opt/microsoft/azuremonitoragent
  if [ ! -f /etc/opt/microsoft/azuremonitoragent/dmiinfo.txt ]; then
    tr '[:upper:]' '[:lower:]' < /sys/devices/virtual/dmi/id/product_uuid > /etc/opt/microsoft/azuremonitoragent/dmiinfo.txt
    tag=$(cat /sys/devices/virtual/dmi/id/chassis_asset_tag)
    case "$tag" in 77*) printf '%s\n' "$tag";; *) printf '\n';; esac >> /etc/opt/microsoft/azuremonitoragent/dmiinfo.txt
  fi
  if [ ! -f /etc/opt/microsoft/azuremonitoragent/config-cache/installinfo.txt ]; then
    cat /proc/sys/kernel/random/uuid > /etc/opt/microsoft/azuremonitoragent/config-cache/installinfo.txt
  fi
  chgrp -R syslog /etc/opt/microsoft/azuremonitoragent
  chmod -R o=,g=rX /etc/opt/microsoft/azuremonitoragent
  chown syslog:syslog /etc/opt/microsoft/azuremonitoragent/config-cache/installinfo.txt
  chmod 0640 /etc/opt/microsoft/azuremonitoragent/dmiinfo.txt /etc/opt/microsoft/azuremonitoragent/config-cache/installinfo.txt
  cat > /etc/opt/microsoft/azuremonitoragent/default <<EOF
MDSD_CONFIG_DIR='/etc/opt/microsoft/azuremonitoragent'
MDSD_LOG_DIR='/var/opt/microsoft/azuremonitoragent/log'
MDSD_ROLE_PREFIX='/run/azuremonitoragent/default'
MDSD_SPOOL_DIRECTORY='/var/opt/microsoft/azuremonitoragent'
MDSD_USE_LOCAL_PERSISTENCY='true'
MDSD_TCMALLOC_RELEASE_FREQ_SEC='1'
MONITORING_USE_GENEVA_CONFIG_SERVICE='false'
ENABLE_MCS='true'
SSL_CERT_DIR='/etc/ssl/certs'
SSL_CERT_FILE='/etc/ssl/certs/ca-certificates.crt'
PA_GIG_BRIDGE_MODE='true'
PA_FLUENT_SOCKET_PORT='13005'
PA_DATA_PORT='13005'
MANAGED_IDENTITY='client_id#$client_id'
EOF
  chmod 0400 /etc/opt/microsoft/azuremonitoragent/default
  # Host release is passed through by buildFHSEnv, never replaced with a vendor distro.
  "$package/bin/ama-shell" -c 'test -d /etc/opt/microsoft/azuremonitoragent/amacoreagent || exit 1; grep -E "^(ID|VERSION_ID|PRETTY_NAME)=" /etc/os-release; uname -r'
  if [ "$stage" = prepare ]; then exit 0; fi
  systemd-run --unit=azuremonitor-coreagent-spike --property=Type=simple --property=Restart=no --property=Delegate=yes --property=LimitCORE=0 "$package/bin/ama-coreagent" -c /etc/opt/microsoft/azuremonitoragent/amacoreagent --configport 12563 --amacalog /var/opt/microsoft/azuremonitoragent/log/amaca.log --giglaport=13005
  sleep 15
  systemctl show azuremonitor-coreagent-spike -p ActiveState -p SubState -p Result -p ExecMainStatus
elif [ "$stage" = collectors ]; then
  systemd-run --unit=azuremonitor-mdsd-spike --property=Type=simple --property=Restart=no --property=Delegate=yes --property=LimitCORE=0 "$package/bin/ama-mdsd" -A -R -c /etc/opt/microsoft/azuremonitoragent/mdsd.xml -r /run/azuremonitoragent/default -S /var/opt/microsoft/azuremonitoragent/eh -L /var/opt/microsoft/azuremonitoragent/events
  systemd-run --unit=azuremonitor-agentlauncher-spike --property=Type=simple --property=Restart=no --property=Delegate=yes --property=LimitNOFILE=65535 --property=LimitCORE=0 "$package/bin/ama-agentlauncher" --fluentBitPath /opt/microsoft/azuremonitoragent/bin/fluent-bit --agentLauncherLogFilePath /var/opt/microsoft/azuremonitoragent/log/agentlauncher.log --agentLauncherStateFilePath /var/opt/microsoft/azuremonitoragent/log/agentlauncher.state.log
  sleep 15
  systemctl show azuremonitor-mdsd-spike azuremonitor-agentlauncher-spike -p ActiveState -p SubState -p Result -p ExecMainStatus
else
  exit 64
fi
