{ config, lib, pkgs, ... }:
let cfg = config.services.azureAgents.defender;
in {
  config = lib.mkIf (cfg.enable && cfg.runtime == "native-host" && cfg.package != null) {
    assertions = [{
      assertion = cfg.package.nativeHost or false;
      message = "MDE native-host mode requires the byte-preserving native-host package, not the FHS diagnostic launcher";
    }];
    # Explicit, host-wide ABI opt-in. NixOS manages/restores this conventional
    # interpreter symlink declaratively; this is NOT ELF patching or nix-ld
    # process wrapping. Do not force away a conflicting owner-selected loader.
    environment.ldso = pkgs.stdenv.cc.bintools.dynamicLinker;
    # Expose the ACTUAL booted kernel's embedded config read-only. The vendor
    # can inspect CONFIG_* via /proc/config.gz; no flags/config are fabricated,
    # no BPF/LSM/sysctl restrictions are relaxed, and unsupported checks remain.
    boot.kernelModules = [ "configs" ];
    systemd.services.mdatp-native-layout = {
      description = "Experimental MDE original read-only vendor path in host mount namespace";
      after = [ "systemd-tmpfiles-setup.service" ];
      before = [ "mdatp-spike.service" ];
      partOf = [ "mdatp-spike.service" ];
      path = [ pkgs.coreutils pkgs.util-linux pkgs.diffutils pkgs.findutils ];
      serviceConfig = {
        Type = "oneshot";
        RemainAfterExit = true;
        PrivateMounts = false;
        ExecStart = "${pkgs.runtimeShell} ${../runtime/mdatp-native-layout.sh} start ${cfg.package.payload} ${config.security.pam.package}/lib/libpam.so.0";
        ExecStop = "${pkgs.runtimeShell} ${../runtime/mdatp-native-layout.sh} stop ${cfg.package.payload} ${config.security.pam.package}/lib/libpam.so.0";
      };
    };
    systemd.services.mdatp-spike = {
      # gzip/zcat are normal runtime helpers for reading that real kernel data.
      path = [ pkgs.gzip ];
      restartTriggers = [ ../runtime/mdatp-native-layout.sh ];
      after = [ "mdatp-native-layout.service" ];
      requires = [ "mdatp-native-layout.service" ];
      serviceConfig.PrivateMounts = false;
    };
  };
}
