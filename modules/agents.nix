{ config, lib, pkgs, ... }:
let
  mde = config.services.azureAgents.defender;
  ama = config.services.azureAgents.monitor;
  agentOptions = name: {
    enable = lib.mkEnableOption "experimental unsupported ${name}; local tests are not a protection or cloud-coverage guarantee";
    package = lib.mkOption {
      type = lib.types.nullOr lib.types.package;
      default = if name == "Defender" then
        import (if mde.runtime == "native-host" then ../pkgs/mdatp-native.nix else ../pkgs/mdatp.nix) { inherit pkgs; }
        else import ../pkgs/azure-monitor-agent.nix { inherit pkgs; };
    };
    acknowledgeUnsupported = lib.mkOption { type = lib.types.bool; default = false; };
  };
in {
  imports = [ ./mdatp-native-host.nix ];
  options.services.azureAgents = {
    defender = agentOptions "Defender" // {
      runtime = lib.mkOption {
        type = lib.types.enum [ "fhs-diagnostic" "native-host" ];
        default = "native-host";
        description = "FHS is diagnostics only (host interception failed). Native-host explicitly enables a host-wide conventional glibc interpreter and read-only vendor bind; unsupported experiment, never a support claim.";
      };
      onboardingFile = lib.mkOption {
        type = lib.types.nullOr lib.types.str;
        default = null;
        description = "Legitimate root-only onboarding JSON at an absolute runtime string path outside the Nix store, never inline material or a Nix path; requires entitlement and telemetry consent.";
      };
    };
    monitor = agentOptions "AMA" // {
      installRuntimeSupport = lib.mkOption {
        type = lib.types.bool;
        default = false;
        description = "Install unsupported monitor units without boot activation for a host-controlled opt-in target; requires acknowledgement and separate image distribution review.";
      };
      managedIdentityClientIdFile = lib.mkOption {
        type = lib.types.nullOr lib.types.str;
        default = null;
        description = "Optional absolute runtime file with only the assigned public UAMI client UUID; no token or store input. Null plus empty selector uses real system identity.";
      };
      managedIdentityClientId = lib.mkOption {
        type = lib.types.str;
        default = "";
        description = "Assigned UAMI client ID, or empty for system-assigned identity. Never a token. IMDS preflight fails once with a non-secret error if unavailable.";
      };
      sources = lib.mkOption {
        type = lib.types.listOf (lib.types.enum [ "cpu" "memory" "disk" "journal" ]);
        default = [ "cpu" "memory" "disk" "journal" ];
        description = "Local source subset; actual associated Azure DCR remains authoritative. Percentage gauges only; unsupported counters fail explicitly.";
      };
      journalFacilities = lib.mkOption {
        type = lib.types.listOf (lib.types.enum ([ "kern" "user" "mail" "daemon" "auth" "syslog" "lpr" "news" "uucp" "cron" "authpriv" "ftp" ] ++ builtins.genList (n: "local${toString n}") 8));
        default = [ "user" "daemon" ];
        description = "Journal facilities forwarded to the native DCR-filtered syslog listener, not a bypass of its severity/facility filters.";
      };
      configurationMode = lib.mkOption {
        type = lib.types.enum [ "azure-association" ];
        default = "azure-association";
        description = "Discover DCR and DCE through real Azure VM associations using native AMCS. Create associations in Azure; this module never impersonates a DCR or injects endpoints. No ARM Reader role required.";
      };
      configTimeoutSec = lib.mkOption { type = lib.types.ints.between 10 600; default = 180; description = "Bounded wait for native DCR cache; timeout diagnoses missing association/permission without a crash loop."; };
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
        description = if mde.runtime == "native-host" then "Unsupported unmodified MDE in host mount namespace" else "Unsupported MDE FHS diagnostics only; not host protection";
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
        { assertion = ama.acknowledgeUnsupported && ama.package != null;
          message = "Independent AMA launcher is unsupported: upstream extension rejects NixOS with exit 51; explicit consent/package required"; }
        { assertion = ama.managedIdentityClientIdFile == null || (lib.hasPrefix "/" ama.managedIdentityClientIdFile && !lib.hasPrefix "/nix/store/" ama.managedIdentityClientIdFile);
          message = "AMA identity selector file must be an absolute runtime path outside the store"; }
        { assertion = ama.managedIdentityClientId == "" || builtins.match "[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}" ama.managedIdentityClientId != null;
          message = "AMA identity selector must be empty (system assigned) or a real assigned UAMI UUID"; }
        { assertion = ama.sources != [] && ama.journalFacilities != []; message = "Select at least one AMA source and journal facility"; }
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
        path = [ pkgs.coreutils pkgs.gnugrep pkgs.diffutils pkgs.util-linux pkgs.shadow pkgs.glibc.bin ];
        preStart = lib.optionalString (ama.package != null) ''
          client_id=${if ama.managedIdentityClientIdFile == null then lib.escapeShellArg ama.managedIdentityClientId else ''"$(cat ${lib.escapeShellArg ama.managedIdentityClientIdFile})"''}
          ${pkgs.python3}/bin/python3 ${../runtime/ama-prerequisites.py} --client-id "$client_id"
          ${pkgs.runtimeShell} ${../runtime/bootstrap-ama.sh} ${ama.package} ${ama.package.payload} "$client_id" prepare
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
        description = "Independent DCR-cache journal/CPU/memory/disk bridge (percentage gauges)";
        after = [ "azuremonitoragent-spike.service" ];
        requires = [ "azuremonitoragent-spike.service" ];
        wantedBy = [ "multi-user.target" ];
        path = [ pkgs.coreutils ];
        script = lib.optionalString (ama.package != null) ''
          for i in $(seq 1 ${toString (builtins.div ama.configTimeoutSec 5)}); do
            if ${if builtins.any (s: s != "journal") ama.sources then "test -f /etc/opt/microsoft/azuremonitoragent/config-cache/metricCounters.json" else "true"} && ${if builtins.elem "journal" ama.sources then "test -f /etc/opt/microsoft/azuremonitoragent/config-cache/syslog.port" else "true"}; then
              exec ${pkgs.python3}/bin/python3 ${../runtime/generate-collectors.py} --sources ${lib.escapeShellArgs ama.sources} --facilities ${lib.escapeShellArgs ama.journalFacilities}
            fi
            sleep 5
          done
          echo 'AMA configuration unavailable: no native DCR cache; check VM rule association, DCE connectivity and identity permissions (no response bodies logged)' >&2
          exit 78
        '';
        serviceConfig = { Type = "oneshot"; RemainAfterExit = true; Restart = "no"; };
      };
      systemd.services.azuremonitor-perf-spike = lib.mkIf (builtins.any (s: s != "journal") ama.sources) {
        description = "Vendor Telegraf, configuration generated from real DCR/IMDS";
        after = [ "azuremonitor-config-spike.service" ];
        requires = [ "azuremonitor-config-spike.service" ];
        wantedBy = [ "multi-user.target" ];
        serviceConfig = {
          ExecStart = if ama.package == null then "" else "${ama.package}/bin/ama-telegraf --config /etc/opt/microsoft/azuremonitoragent/telegraf.conf";
          Restart = "no"; LimitCORE = 0;
        };
      };
      systemd.services.azuremonitor-journal-spike = lib.mkIf (builtins.elem "journal" ama.sources) {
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
        path = [ pkgs.systemd ];
        after = [ "azuremonitor-config-spike.service" ];
        # Do not pull a failed closed agent back up through dependency activation.
        unitConfig.Requisite = "azuremonitor-config-spike.service";
        serviceConfig = {
          Type = "oneshot";
          ExecStart = "${pkgs.python3}/bin/python3 ${../runtime/generate-collectors.py} --refresh --sources ${lib.escapeShellArgs ama.sources} --facilities ${lib.escapeShellArgs ama.journalFacilities}";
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
