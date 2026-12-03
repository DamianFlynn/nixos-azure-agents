# Full, byte-preserving AMA bundle from the publisher manifest observed on Ubuntu.
# Runtime is Azure-only under Microsoft Software License Terms, NOT Apache;
# only the separate extension installer is Apache. We never run its installer.
{ pkgs, source ? (import ./ama-sources.nix).stable }:
let
  version = source.version;
  payload = pkgs.stdenvNoCC.mkDerivation {
    pname = "azure-monitor-agent-vendor-payload";
    inherit version;
    src = pkgs.fetchurl {
      url = source.url;
      sha256 = source.archiveHash;
    };
    nativeBuildInputs = [ pkgs.unzip pkgs.dpkg ];
    unpackPhase = ''unzip -q "$src" -d bundle'';
    installPhase = ''
      mkdir -p "$out/share/vendor-control" "$out/share/vendor-deb-root"
      mv bundle "$out/share/vendor-bundle"
      bundle="$out/share/vendor-bundle"
      deb="$bundle/packages/azuremonitoragent_${version}_x86_64.deb"
      echo '${source.debHash}  '"$deb" | sha256sum -c -
      dpkg-deb -x "$deb" "$out/share/vendor-deb-root"
      dpkg-deb -e "$deb" "$out/share/vendor-control"
      (cd "$out/share/vendor-deb-root"; md5sum --check ../vendor-control/md5sums)
      cp -a "$out/share/vendor-deb-root/opt" "$out/"
      # Exact copies made by wrapper agent.py:359-380. No ELF edits.
      # Keep the DEB mdsd/mdsdmgr/fluent-bit fallback selected on Ubuntu 24.04:
      # optional shared variants need libssl.so.1.1 (wrapper:397-411 checks ldd).
      # These canonical DEB hashes match the running reference; no EOL SSL shim.
      bin="$out/opt/microsoft/azuremonitoragent/bin"
      cp "$bundle/amaCoreAgentBin/amacoreagent_x86_64" "$bin/amacoreagent"
      cp "$bundle/amaCoreAgentBin/liblz4x64.so" "$bin/liblz4x64.so"
      cp "$bundle/agentLauncherBin/agentlauncher_x86_64" "$bin/agentlauncher"
      chmod +x "$bin/amacoreagent" "$bin/agentlauncher" "$bin/mdsd" "$bin/mdsdmgr" "$bin/fluent-bit"
      cmp "$bundle/amaCoreAgentBin/amacoreagent_x86_64" "$bin/amacoreagent"
      cmp "$bundle/agentLauncherBin/agentlauncher_x86_64" "$bin/agentlauncher"
      cmp "$out/share/vendor-deb-root/opt/microsoft/azuremonitoragent/bin/mdsd" "$bin/mdsd"
      (cd "$out"; find opt -type f -print0 | sort -z | xargs -0 sha256sum > share/assembled-vendor.sha256)
    '';
    dontFixup = true;
    meta = {
      license = pkgs.lib.licenses.unfree;
      platforms = [ "x86_64-linux" ];
      description = "Unmodified full AMA vendor bundle; Azure subscription terms, unsupported NixOS";
    };
  };
  mkEnv = name: command: pkgs.buildFHSEnv {
    inherit name;
    targetPkgs = p: with p; [
      glibc stdenv.cc.cc.lib systemd openssl curl zlib libuuid icu krb5
      lttng-ust libunwind libcap xz bzip2 bash coreutils findutils
      gnugrep gnused procps util-linux cacert python3
    ];
    extraBwrapArgs = [
      "--ro-bind ${payload}/opt/microsoft/azuremonitoragent /opt/microsoft/azuremonitoragent"
      "--bind-try /etc/opt/microsoft/azuremonitoragent /etc/opt/microsoft/azuremonitoragent"
    ];
    profile = ''
      export LD_LIBRARY_PATH=/opt/microsoft/azuremonitoragent/lib:/opt/microsoft/azuremonitoragent/bin
      export LD_PRELOAD=
      export LD_AUDIT=
      export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1
      export DOTNET_BUNDLE_EXTRACT_BASE_DIR=/root/.net
      if [ -r /etc/opt/microsoft/azuremonitoragent/default ]; then
        set -a
        . /etc/opt/microsoft/azuremonitoragent/default
        set +a
      fi
    '';
    runScript = command;
    meta = payload.meta;
  };
  mdsd = mkEnv "ama-mdsd" "/opt/microsoft/azuremonitoragent/bin/mdsd";
  core = mkEnv "ama-coreagent" "/opt/microsoft/azuremonitoragent/bin/amacoreagent";
  launcher = mkEnv "ama-agentlauncher" "/opt/microsoft/azuremonitoragent/bin/agentlauncher";
  shell = mkEnv "ama-shell" "${pkgs.bash}/bin/bash";
  # Host performance inputs must observe the host filesystem, not FHS tmpfs.
  # Invoke the original ELF with an external compatible loader; no ELF patch,
  # global stub-ld replacement, mount namespace or fake rootfs prefix.
  telegraf = pkgs.writeShellScriptBin "ama-telegraf" ''
    unset LD_PRELOAD LD_AUDIT HOST_MOUNT_PREFIX
    exec ${pkgs.stdenv.cc.bintools.dynamicLinker} --library-path ${pkgs.lib.makeLibraryPath [ pkgs.glibc pkgs.stdenv.cc.cc.lib ]} ${payload}/opt/microsoft/azuremonitoragent/bin/telegraf "$@"
  '';
in pkgs.symlinkJoin {
  name = "azure-monitor-agent-spike-${version}";
  paths = [ mdsd core launcher shell telegraf ];
  passthru = { inherit payload version source; };
  meta = payload.meta;
}
