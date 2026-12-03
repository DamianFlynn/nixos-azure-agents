#!/bin/sh
# Independent unsupported NixOS launcher, NOT the Apache VM-extension installer.
# Vendor agent.py references: copies 359-411, environment 904-925/1179-1225.
# Upstream unit templates define core/launcher arguments; -d is omitted from
# mdsd only to keep foreground supervision in our own Type=simple unit.
set -eu
package=$1
payload=$2
client_id=$3
stage=prepare
test "$(id -u)" = 0
case "$client_id" in *[!0-9a-fA-F-]*) echo 'AMA invalid identity selector' >&2; exit 64;; esac
(cd "$payload"; sha256sum --check share/assembled-vendor.sha256)
if [ "$stage" = core ] || [ "$stage" = prepare ]; then
  # Reviewed DEB postinst:14-15 and 26-119 (account, writable trees, real DMI).
  # The NixOS module owns accounts; do not mutate users from runtime scripts.
  id syslog >/dev/null 2>&1 || { echo 'AMA prerequisite: module syslog account missing' >&2; exit 78; }
  install -d -m 0750 -o root -g syslog /etc/opt/microsoft/azuremonitoragent
  # Install the selected vendor base XML verbatim across pin changes, but never
  # silently overwrite an unrecognised local modification. This is separate
  # from native generated heartbeat cache (the base XML is equal in 1.46.0/1).
  base=/etc/opt/microsoft/azuremonitoragent/mdsd.xml
  receipt=/etc/opt/microsoft/azuremonitoragent/community-base-config.sha256
  source="$payload/share/vendor-deb-root/etc/opt/microsoft/azuremonitoragent/mdsd.xml"
  if [ -f "$base" ]; then
    actual=$(sha256sum "$base"); actual=${actual%% *}
    if [ -f "$receipt" ]; then
      read -r expected < "$receipt"
      test "$actual" = "$expected" || { echo 'AMA base configuration drift: runtime mdsd.xml differs from managed receipt; refusing overwrite' >&2; exit 78; }
    else
      cmp -s "$base" "$source" || { echo 'AMA base configuration is not yet managed and differs from selected package; restore known package before upgrade' >&2; exit 78; }
    fi
  fi
  cp -an "$payload/share/vendor-deb-root/etc/opt/microsoft/azuremonitoragent/." /etc/opt/microsoft/azuremonitoragent/
  install -m 0640 -o root -g syslog "$source" "$base.new"
  mv "$base.new" "$base"
  expected=$(sha256sum "$source"); expected=${expected%% *}
  printf '%s\n' "$expected" > "$receipt"
  chmod 0600 "$receipt"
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
EOF
  if [ -n "$client_id" ]; then
    printf "MANAGED_IDENTITY='client_id#%s'\n" "$client_id" >> /etc/opt/microsoft/azuremonitoragent/default
  fi
  chmod 0400 /etc/opt/microsoft/azuremonitoragent/default
  # Host release is passed through by buildFHSEnv, never replaced with a vendor distro.
  "$package/bin/ama-shell" -c 'test -d /etc/opt/microsoft/azuremonitoragent/amacoreagent || exit 1; grep -E "^(ID|VERSION_ID|PRETTY_NAME)=" /etc/os-release; uname -r'
fi
