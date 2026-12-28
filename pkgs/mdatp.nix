{ pkgs }:
let
  version = "101.26102.0001";
  payload = pkgs.stdenvNoCC.mkDerivation {
    pname = "mdatp-vendor-payload";
    inherit version;
    src = pkgs.fetchurl {
      url = "https://packages.microsoft.com/ubuntu/24.04/prod/pool/main/m/mdatp/mdatp_${version}_amd64.deb";
      sha256 = "455df6f4f38b89c1b443c4153d55532a7e4c5a6b4138729a808b42b7633f2e3e";
    };
    nativeBuildInputs = [ pkgs.dpkg ];
    unpackPhase = ''dpkg-deb -x "$src" unpacked'';
    installPhase = ''
      mkdir -p "$out"
      cp -a unpacked/opt "$out/"
      # Keep the original payload, including notices, untouched. Do not execute
      # maintainer scripts, strip/patch ELF, defeat integrity checks or onboard.
      mkdir -p "$out/share/vendor-control"
      dpkg-deb -e "$src" "$out/share/vendor-control"
    '';
    dontFixup = true;
    meta = {
      license = pkgs.lib.licenses.unfree;
      platforms = [ "x86_64-linux" ];
      description = "Unmodified MDE payload; unsupported NixOS experiment, not protection";
    };
  };
  mkEnv = name: command: pkgs.buildFHSEnv {
    inherit name;
    targetPkgs = p: with p; [
      glibc stdenv.cc.cc.lib systemd libselinux libseccomp util-linux
      openssl libcap acl zlib fuse sqlite pcre2 iptables libmnl elfutils pam
      coreutils gnugrep gnused gzip bash curl cacert
    ];
    extraBwrapArgs = [
      "--ro-bind ${payload}/opt/microsoft/mdatp /opt/microsoft/mdatp"
      "--bind-try /etc/opt/microsoft/mdatp /etc/opt/microsoft/mdatp"
    ];
    profile = ''
      export LD_LIBRARY_PATH=/opt/microsoft/mdatp/lib
      export LD_PRELOAD=
      export LD_AUDIT=
      export MALLOC_ARENA_MAX=2
      export ENABLE_CRASHPAD=1
      cd /opt/microsoft/mdatp/sbin
    '';
    runScript = "/opt/microsoft/mdatp/sbin/${command}";
    meta = payload.meta;
  };
  client = mkEnv "mdatp" "wdavdaemonclient";
  daemon = mkEnv "mdatp-daemon" "wdavdaemon";
in pkgs.symlinkJoin {
  name = "mdatp-spike-${version}";
  paths = [ client daemon ];
  passthru = { inherit payload version; };
  meta = payload.meta;
}
