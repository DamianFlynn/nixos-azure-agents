{ pkgs }:
let
  original = import ./mdatp.nix { inherit pkgs; };
  inherit (original) payload version;
  libraries = with pkgs; [ glibc stdenv.cc.cc.lib systemd libselinux libseccomp util-linux openssl libcap acl zlib fuse sqlite pcre2 iptables libmnl elfutils pam ];
  # The vendor eBPF loader DT_NEEDED includes libelf.so.1. Its absence causes
  # opaque SDK error -1/Netlink fallback; satisfy ABI, never bypass validation.
  systemLibraryPath = pkgs.lib.makeLibraryPath libraries;
  libraryPath = "/opt/microsoft/mdatp/lib:" + systemLibraryPath;
  executable = name: binary: pkgs.writeShellScriptBin name ''
    unset LD_PRELOAD LD_AUDIT
    export LD_LIBRARY_PATH=${pkgs.lib.escapeShellArg libraryPath}
    export MALLOC_ARENA_MAX=2 ENABLE_CRASHPAD=1
    cd /opt/microsoft/mdatp/sbin
    exec /opt/microsoft/mdatp/sbin/${binary} "$@"
  '';
in pkgs.symlinkJoin {
  name = "mdatp-native-host-experiment-${version}";
  paths = [ (executable "mdatp" "wdavdaemonclient") (executable "mdatp-daemon" "wdavdaemon") ];
  passthru = { inherit payload version libraryPath systemLibraryPath; nativeHost = true; };
  meta = payload.meta // { description = "Unmodified MDE, experimental host namespace layout; requires explicit module ABI opt-in, not vendor support"; };
}
