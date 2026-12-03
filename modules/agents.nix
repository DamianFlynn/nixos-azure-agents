{ config, lib, pkgs, ... }:
let
  mde = config.services.azureAgents.defender;
  ama = config.services.azureAgents.monitor;
  agentOptions = name: {
    enable = lib.mkEnableOption "unofficial unsupported ${name}; Defender real-time protection failed and eBPF did not initialise in last testing (experimental, not host protection)";
    package = lib.mkOption { type = lib.types.nullOr lib.types.package; default = if name == "Defender" then import ../pkgs/mdatp.nix { inherit pkgs; } else import ../pkgs/azure-monitor-agent.nix { inherit pkgs; }; };
    acknowledgeUnsupported = lib.mkOption { type = lib.types.bool; default = false; };
  };
in {
  options.services.azureAgents = {
    defender = agentOptions "Defender" // {
      onboardingFile = lib.mkOption {
        type = lib.types.nullOr lib.types.str;
        default = null;
        description = "Experimental: onboarding and on-demand scans work; host real-time protection failed and eBPF did not initialise. Supply root-only onboarding JSON at an absolute runtime string path outside the Nix store, never inline material or a Nix path. Requires separate entitlement and telemetry consent.";
      };
    };
    monitor = agentOptions "AMA" // {
      installRuntimeSupport = lib.mkOption {
        type = lib.types.bool;
        default = false;
        description = "Install monitor units without boot activation for a host-controlled runtime opt-in target. Still embeds unfree software; image distribution rights need separate review.";
      };
      managedIdentityClientId = lib.mkOption {
        type = lib.types.str;
        default = "";
        description = "Public client ID of the UAMI actually assigned to this Azure VM; never an access token";
      };
      managedIdentityClientIdFile = lib.mkOption {
        type = lib.types.nullOr lib.types.str;
        default = null;
        description = "Optional absolute runtime file containing only the public assigned UAMI client UUID; validated before launch. No tokens.";
      };
      environmentFile = lib.mkOption {
        type = lib.types.str;
        default = "/etc/opt/microsoft/azuremonitoragent/default";
        description = "Runtime bootstrap env derived from reviewed upstream wrapper, not workspace keys";
      };
    };
  };
  config = lib.mkMerge [
    (lib.mkIf mde.enable {
      assertions = [
        { assertion = mde.acknowledgeUnsupported && mde.package != null;
          message = "Defender spike requires explicit unsupported consent and package"; }
        { assertion = mde.onboardingFile == null || (lib.hasPrefix "/" mde.onboardingFile && !lib.hasPrefix "/nix/store/" mde.onboardingFile);
          message = "Onboarding must be a runtime file outside the Nix store"; }
      ];
      users.groups.mdatp = {};
      users.users.mdatp = { isSystemUser = true; group = "mdatp"; };
      environment.systemPackages = lib.optional (mde.package != null) mde.package;
      systemd.tmpfiles.rules = [
        "d /etc/opt/microsoft/mdatp 0700 root root -"
        "d /etc/opt/microsoft/mdatp/managed 0700 root root -"
        "d /var/opt/microsoft/mdatp 0750 root mdatp -"
        "d /var/log/microsoft/mdatp 0750 root mdatp -"
      ];
      systemd.services.mdatp-spike = {
        description = "Unsupported unmodified MDE payload in FHS namespace";
        after = [ "network-online.target" ];
        wants = [ "network-online.target" ];
        wantedBy = [ "multi-user.target" ];
        preStart = lib.optionalString (mde.onboardingFile != null) ''
          test -f ${lib.escapeShellArg mde.onboardingFile}
          install -m 0600 -o root -g root ${lib.escapeShellArg mde.onboardingFile} /etc/opt/microsoft/mdatp/mdatp_onboard.json
        '';
        path = [ pkgs.coreutils ];
        serviceConfig = {
          ExecStart = if mde.package == null then "" else "${mde.package}/bin/mdatp-daemon";
          Type = "simple";
          LimitNOFILE = 65536;
          LimitCORE = 0;
          Delegate = true;
          Restart = "no"; # Inspect first failure; never hide a tamper refusal in retries.
        };
      };
    })
    (lib.mkIf (ama.enable || ama.installRuntimeSupport) {
      assertions = [
        { assertion = (ama.acknowledgeUnsupported || ama.installRuntimeSupport) && ama.package != null;
          message = "Independent AMA launcher is unsupported: upstream extension rejects NixOS with exit 51; explicit consent/package required"; }
        { assertion = builtins.match "[0-9a-fA-F-]{36}" ama.managedIdentityClientId != null || (ama.managedIdentityClientIdFile != null && lib.hasPrefix "/" ama.managedIdentityClientIdFile && !lib.hasPrefix "/nix/store/" ama.managedIdentityClientIdFile);
          message = "AMA requires the real assigned UAMI client ID"; }
        { assertion = ama.environmentFile == "/etc/opt/microsoft/azuremonitoragent/default";
          message = "This prototype validates only its generated default environment location"; }
      ];
      users.groups.syslog = {};
      users.users.syslog = { isSystemUser = true; group = "syslog"; };
      systemd.tmpfiles.rules = [
        "d /etc/opt/microsoft/azuremonitoragent 0750 root syslog -"
        "d /etc/opt/microsoft/azuremonitoragent/config-cache 0750 syslog syslog -"
        "d /etc/opt/microsoft/azuremonitoragent/amacoreagent 0750 syslog syslog -"
        "d /var/opt/microsoft/azuremonitoragent 0750 syslog syslog -"
        "d /run/azuremonitoragent 0750 syslog syslog -"
      ];
      systemd.services.azuremonitor-coreagent-spike = {
        description = "Independent unsupported AMA CoreAgent (no VM extension or false distro identity)";
        after = [ "network-online.target" ];
        wants = [ "network-online.target" ];
        wantedBy = [ "multi-user.target" ];
        path = [ pkgs.coreutils pkgs.gnugrep pkgs.util-linux pkgs.shadow pkgs.glibc.bin ];
        preStart = lib.optionalString (ama.package != null) ''
          ${pkgs.runtimeShell} ${../runtime/bootstrap-ama.sh} ${ama.package} ${ama.package.payload} ${if ama.managedIdentityClientIdFile == null then lib.escapeShellArg ama.managedIdentityClientId else ''"$(cat ${lib.escapeShellArg ama.managedIdentityClientIdFile})"''} prepare
        '';
        serviceConfig = {
          Type = "simple";
          ExecStart = if ama.package == null then "" else "${ama.package}/bin/ama-coreagent -c /etc/opt/microsoft/azuremonitoragent/amacoreagent --configport 12563 --amacalog /var/opt/microsoft/azuremonitoragent/log/amaca.log --giglaport=13005";
          Delegate = true;
          Restart = "no";
          LimitCORE = 0;
        };
      };
      systemd.services.azuremonitoragent-spike = {
        description = "Independent unsupported AMA foreground collector; upstream binaries unchanged";
        after = [ "network-online.target" "azuremonitor-coreagent-spike.service" ];
        requires = [ "azuremonitor-coreagent-spike.service" ];
        wantedBy = [ "multi-user.target" ];
        serviceConfig = {
          Type = "simple";
          ExecStart = if ama.package == null then "" else "${ama.package}/bin/ama-mdsd -A -R -c /etc/opt/microsoft/azuremonitoragent/mdsd.xml -r /run/azuremonitoragent/default -S /var/opt/microsoft/azuremonitoragent/eh -L /var/opt/microsoft/azuremonitoragent/events";
          Delegate = true;
          Restart = "no";
          LimitCORE = 0;
        };
      };
      systemd.services.azuremonitor-agentlauncher-spike = {
        description = "Independent unsupported AMA launcher; no extension support claim";
        after = [ "azuremonitor-coreagent-spike.service" ];
        requires = [ "azuremonitor-coreagent-spike.service" ];
        wantedBy = [ "multi-user.target" ];
        serviceConfig = {
          Type = "simple";
          ExecStart = if ama.package == null then "" else "${ama.package}/bin/ama-agentlauncher --fluentBitPath /opt/microsoft/azuremonitoragent/bin/fluent-bit --agentLauncherLogFilePath /var/opt/microsoft/azuremonitoragent/log/agentlauncher.log --agentLauncherStateFilePath /var/opt/microsoft/azuremonitoragent/log/agentlauncher.state.log";
          Delegate = true;
          LimitNOFILE = 65535;
          Restart = "no";
          LimitCORE = 0;
        };
      };
      systemd.services.azuremonitor-config-spike = {
        description = "Independent DCR-cache journal/CPU configuration (narrow spike profile)";
        after = [ "azuremonitoragent-spike.service" ];
        requires = [ "azuremonitoragent-spike.service" ];
        wantedBy = [ "multi-user.target" ];
        path = [ pkgs.coreutils ];
        script = lib.optionalString (ama.package != null) ''
          for i in $(seq 1 36); do
            if test -f /etc/opt/microsoft/azuremonitoragent/config-cache/metricCounters.json && test -f /etc/opt/microsoft/azuremonitoragent/config-cache/syslog.port; then
              exec ${ama.package}/bin/ama-shell -c 'python3 ${../runtime/generate-collectors.py}'
            fi
            sleep 5
          done
          exit 1
        '';
        serviceConfig = { Type = "oneshot"; RemainAfterExit = true; Restart = "no"; };
      };
      systemd.services.azuremonitor-perf-spike = {
        description = "Vendor Telegraf, configuration generated from real DCR/IMDS";
        after = [ "azuremonitor-config-spike.service" ];
        requires = [ "azuremonitor-config-spike.service" ];
        wantedBy = [ "multi-user.target" ];
        serviceConfig = {
          ExecStart = if ama.package == null then "" else "${ama.package}/bin/ama-telegraf --config /etc/opt/microsoft/azuremonitoragent/telegraf.conf";
          Restart = "no"; LimitCORE = 0;
        };
      };
      systemd.services.azuremonitor-journal-spike = {
        description = "Nix-native rsyslog imjournal to actual DCR listener";
        after = [ "azuremonitor-config-spike.service" ];
        requires = [ "azuremonitor-config-spike.service" ];
        wantedBy = [ "multi-user.target" ];
        preStart = "install -d -m 0750 /var/opt/microsoft/azuremonitoragent/rsyslog";
        path = [ pkgs.coreutils ];
        serviceConfig = {
          ExecStart = "${pkgs.rsyslog}/bin/rsyslogd -n -i /run/azuremonitoragent/rsyslog.pid -f /etc/opt/microsoft/azuremonitoragent/rsyslog.conf";
          Restart = "no"; LimitCORE = 0;
        };
      };
      systemd.services.azuremonitor-config-refresh-spike = {
        description = "Refresh independently generated configs only when native DCR cache changes";
        after = [ "azuremonitor-config-spike.service" ];
        # Do not pull a failed closed agent back up through dependency activation.
        unitConfig.Requisite = "azuremonitor-config-spike.service";
        serviceConfig = {
          Type = "oneshot";
          ExecStart = if ama.package == null then "" else "${ama.package}/bin/ama-shell -c 'python3 ${../runtime/generate-collectors.py} --refresh'";
          Restart = "no";
        };
      };
      systemd.timers.azuremonitor-config-refresh-spike = {
        wantedBy = [ "timers.target" ];
        timerConfig = { OnBootSec = "2m"; OnUnitActiveSec = "30s"; };
      };
    })
    (lib.mkIf (ama.installRuntimeSupport && !ama.enable) {
      systemd.services = lib.genAttrs [
        "azuremonitor-coreagent-spike" "azuremonitoragent-spike"
        "azuremonitor-agentlauncher-spike" "azuremonitor-config-spike"
        "azuremonitor-perf-spike" "azuremonitor-journal-spike"
      ] (_: { wantedBy = lib.mkForce []; });
      systemd.timers.azuremonitor-config-refresh-spike.wantedBy = lib.mkForce [];
    })
  ];
}
