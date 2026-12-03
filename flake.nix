{
  description = "Unofficial unsupported Azure agent recipes for NixOS (no Microsoft endorsement)";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.05";
  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; config.allowUnfree = true; };
      ama = import ./pkgs/azure-monitor-agent.nix { inherit pkgs; };
      amaPrevious = import ./pkgs/azure-monitor-agent.nix { inherit pkgs; source = (import ./pkgs/ama-sources.nix).previous; };
      mdatp = import ./pkgs/mdatp-native.nix { inherit pkgs; };
      mdatpDiagnostic = import ./pkgs/mdatp.nix { inherit pkgs; };
      configuration = enabled: runtime: nixpkgs.lib.nixosSystem {
        inherit system;
        modules = [ self.nixosModules.default ({ ... }: {
          system.stateVersion = "26.05";
          nixpkgs.config.allowUnfree = true;
          boot.loader.grub.enable = false;
          fileSystems."/" = { device = "/dev/vda"; fsType = "ext4"; };
          services.azureAgents.monitor = { enable = enabled; acknowledgeUnsupported = true; managedIdentityClientId = "00000000-0000-0000-0000-000000000000"; };
          services.azureAgents.defender = { enable = enabled; acknowledgeUnsupported = true; inherit runtime; };
        }) ];
      };
      byteCheck = agent: pkgs.runCommand "ama-original-bytes-${agent.version}" {} ''
        cd ${agent.payload}
        sha256sum --check share/assembled-vendor.sha256
        cmp share/vendor-bundle/amaCoreAgentBin/amacoreagent_x86_64 opt/microsoft/azuremonitoragent/bin/amacoreagent
        cmp share/vendor-bundle/agentLauncherBin/agentlauncher_x86_64 opt/microsoft/azuremonitoragent/bin/agentlauncher
        cmp share/vendor-deb-root/opt/microsoft/azuremonitoragent/bin/mdsd opt/microsoft/azuremonitoragent/bin/mdsd
        touch "$out"
      '';
    in {
      packages.${system} = {
        azure-monitor-agent = ama;
        azure-monitor-agent-previous = amaPrevious;
        ama-payload = ama.payload;
        inherit mdatp;
        mdatp-native = mdatp;
        mdatp-fhs-diagnostic = mdatpDiagnostic;
        mdatp-payload = mdatp.payload;
      };
      nixosModules.default = import ./modules/agents.nix;
      nixosModules.monitor = self.nixosModules.default;
      nixosModules.defender = self.nixosModules.default;
      overlays.default = final: prev: {
        azure-monitor-agent = import ./pkgs/azure-monitor-agent.nix { pkgs = final; };
        mdatp = import ./pkgs/mdatp-native.nix { pkgs = final; };
        mdatp-fhs-diagnostic = import ./pkgs/mdatp.nix { pkgs = final; };
      };
      checks.${system} = {
        evaluation = let
          native = (configuration true "native-host").config;
          diagnostic = (configuration true "fhs-diagnostic").config;
        in assert !(configuration false "native-host").config.services.azureAgents.monitor.enable;
          assert !(configuration false "native-host").config.services.azureAgents.defender.enable;
          assert builtins.all (a: a.assertion) native.assertions;
          assert builtins.all (a: a.assertion) diagnostic.assertions;
          assert builtins.elem "configs" native.boot.kernelModules;
          pkgs.runCommand "module-evaluation-both-defender-modes" {} ''
            test -e ${native.systemd.units."azuremonitor-coreagent-spike.service".unit}
            test -e ${native.systemd.units."mdatp-spike.service".unit}
            test -e ${native.systemd.units."mdatp-native-layout.service".unit}
            test -e ${diagnostic.systemd.units."mdatp-spike.service".unit}
            touch "$out"
          '';
        ama-bytes = byteCheck ama;
        ama-previous-bytes = byteCheck amaPrevious;
        mdatp-bytes = pkgs.runCommand "mdatp-original-bytes" {} ''
          cd ${mdatp.payload}
          md5sum --check share/vendor-control/md5sums
          test -f opt/microsoft/mdatp/resources/ThirdPartyNotice
          grep -Fx 'PRODUCT_VERSION=${mdatp.version}' opt/microsoft/mdatp/conf/BuildInfo
          touch "$out"
        '';
        mde-native-libraries = pkgs.runCommand "mde-native-ebpf-library-resolution" {} ''
          export LD_LIBRARY_PATH=${mdatp.payload}/opt/microsoft/mdatp/lib:${mdatp.systemLibraryPath}
          ${pkgs.stdenv.cc.bintools.dynamicLinker} --list ${mdatp.payload}/opt/microsoft/mdatp/lib/libebpf_loader.so > "$out"
          grep 'libelf.so.1' "$out"
        '';
        collector = pkgs.runCommand "collector-unit-tests" { nativeBuildInputs = [ pkgs.python3 ]; } ''
          export PYTHONDONTWRITEBYTECODE=1
          python3 ${./tests/test_collectors.py} ${./runtime/generate-collectors.py}
          touch "$out"
        '';
        discovery = pkgs.runCommand "publisher-discovery-unit-tests" { nativeBuildInputs = [ pkgs.python3 ]; } ''
          export PYTHONDONTWRITEBYTECODE=1
          cp -r ${./tools} tools
          mkdir tests
          cp ${./tests/test_discovery.py} tests/test_discovery.py
          cp -r ${./tests/fixtures} tests/fixtures
          python3 tests/test_discovery.py
          touch "$out"
        '';
        vm = pkgs.testers.runNixOSTest (import ./tests/vm.nix { module = self.nixosModules.default; });
        ama-offline-vm = pkgs.testers.runNixOSTest (import ./tests/ama-offline-vm.nix { inherit pkgs ama; });
        mde-layout-offline-vm = pkgs.testers.runNixOSTest (import ./tests/mde-layout-offline-vm.nix { inherit pkgs; });
      };
    };
}
