#!/bin/sh
# Conventional vendor path + immutable original bytes in the HOST namespace.
# No private mount namespace, patched interpreter/RPATH, fake OS or policy bypass.
set -eu
action=$1
payload=$2
pam_source=$3
pam_target=/usr/lib/x86_64-linux-gnu/libpam.so.0
pam_state=/var/lib/azure-agents-mdatp-native-layout
pam_marker=$pam_state/owned-pam-link
target=/opt/microsoft/mdatp
marker=/run/azure-agents-mdatp-native-layout
[ "$(readlink /proc/self/ns/mnt)" = "$(readlink /proc/1/ns/mnt)" ] || { echo 'MDE native layout refused: not in host mount namespace' >&2; exit 78; }
case "$action" in
start)
  # The unmodified loader searches conventional PAM paths for uprobes. This
  # aliases the ACTUAL host security.pam.package inode, never a substitute PAM
  # implementation or authentication-policy change.
  test -r "$pam_source" || { echo 'MDE native layout: actual host PAM missing' >&2; exit 78; }
  if [ -e "$pam_target" ] || [ -L "$pam_target" ]; then
    test "$pam_target" -ef "$pam_source" || { echo 'MDE native layout: foreign PAM path; refusing replacement' >&2; exit 78; }
  fi
  if [ -e "$pam_marker" ]; then
    read -r owned_pam < "$pam_marker"
    test "$owned_pam" = "$pam_source" && test -L "$pam_target" && test "$(readlink "$pam_target")" = "$pam_source" || { echo 'MDE native layout: owned PAM marker/link drift' >&2; exit 78; }
  fi
  if [ -e "$marker" ]; then
    read -r previous < "$marker"
    test "$previous" = "$payload" && mountpoint -q "$target" && test "$target/sbin/wdavdaemon" -ef "$payload/opt/microsoft/mdatp/sbin/wdavdaemon" || { echo 'MDE native layout drift; refusing to replace an unexpected mount' >&2; exit 78; }
    case ",$(findmnt -rn -o OPTIONS --mountpoint "$target")," in *,ro,*) ;; *) echo 'MDE native layout: read-only mount drift' >&2; exit 78;; esac
    exit 0
  fi
  mountpoint -q "$target" && { echo 'MDE native layout refused: foreign mount already exists' >&2; exit 78; }
  if [ -d "$target" ] && [ -n "$(find "$target" -mindepth 1 -maxdepth 1 -print -quit)" ]; then
    echo 'MDE native layout refused: vendor target is not empty' >&2; exit 78
  fi
  (cd "$payload"; md5sum --strict --check share/vendor-control/md5sums)
  mkdir -p "$target"
  mount --bind "$payload/opt/microsoft/mdatp" "$target"
  if ! mount -o remount,bind,ro "$target"; then umount "$target"; exit 78; fi
  complete=0
  created_pam=0
  trap 'if [ "$complete" = 0 ]; then if [ "$created_pam" = 1 ]; then rm -f "$pam_target" "$pam_marker"; fi; umount "$target" || true; fi' EXIT
  if [ ! -e "$pam_target" ]; then
    mkdir -p /usr/lib/x86_64-linux-gnu
    install -d -m 0700 "$pam_state"
    ln -s "$pam_source" "$pam_target"
    created_pam=1
    printf '%s\n' "$pam_source" > "$pam_marker"
    chmod 0600 "$pam_marker"
  fi
  printf '%s\n' "$payload" > "$marker"
  chmod 0600 "$marker"
  complete=1
  trap - EXIT
  ;;
stop)
  test -e "$marker" || exit 0
  read -r previous < "$marker"
  test "$previous" = "$payload" || { echo 'MDE native layout drift: refusing foreign cleanup' >&2; exit 78; }
  # Validate all owned paths BEFORE changing any of them.
  if [ -e "$pam_marker" ]; then
    read -r owned_pam < "$pam_marker"
    test "$owned_pam" = "$pam_source" && test -L "$pam_target" && test "$(readlink "$pam_target")" = "$pam_source" && test "$pam_target" -ef "$pam_source" || { echo 'MDE native layout: PAM link drift; refusing foreign cleanup' >&2; exit 78; }
  fi
  if mountpoint -q "$target"; then
    test "$target/sbin/wdavdaemon" -ef "$payload/opt/microsoft/mdatp/sbin/wdavdaemon" || { echo 'MDE native layout: mount drift; refusing foreign cleanup' >&2; exit 78; }
    umount "$target"
  fi
  if [ -e "$pam_marker" ]; then
    rm "$pam_target" "$pam_marker"
    rmdir "$pam_state" || true
  fi
  rm "$marker"
  rmdir "$target" || true
  ;;
*) exit 64;;
esac
