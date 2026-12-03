{
  description = "Unofficial unsupported Azure agent recipes for NixOS (no Microsoft endorsement)";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.05";
  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; config.allowUnfree = true; };
      ama = import ./pkgs/azure-monitor-agent.nix { inherit pkgs; };
      mdatp = import ./pkgs/mdatp.nix { inherit pkgs; };
      configuration = enabled: nixpkgs.lib.nixosSystem {
        inherit system;
        modules = [ self.nixosModules.default ({ lib, ... }: {
          system.stateVersion = "26.05";
          nixpkgs.config.allowUnfree = true;
          boot.loader.grub.enable = false;
          fileSystems."/" = { device = "/dev/vda"; fsType = "ext4"; };
          services.azureAgents.monitor = { enable = enabled; acknowledgeUnsupported = true; managedIdentityClientId = "00000000-0000-0000-0000-000000000000"; };
          services.azureAgents.defender = { enable = enabled; acknowledgeUnsupported = true; };
        }) ];
      };
    in {
      packages.${system} = {
        azure-monitor-agent = ama;
        ama-payload = ama.payload;
        inherit mdatp;
        mdatp-payload = mdatp.payload;
      };
      nixosModules.default = import ./modules/agents.nix;
      nixosModules.monitor = self.nixosModules.default;
      nixosModules.defender = self.nixosModules.default;
      overlays.default = final: prev: {
        azure-monitor-agent = import ./pkgs/azure-monitor-agent.nix { pkgs = final; };
        mdatp = import ./pkgs/mdatp.nix { pkgs = final; };
      };
      checks.${system} = {
        evaluation = assert !(configuration false).config.services.azureAgents.monitor.enable;
          assert !(configuration false).config.services.azureAgents.defender.enable;
          pkgs.runCommand "module-evaluation" {} ''
            test -e ${(configuration true).config.systemd.units."azuremonitor-coreagent-spike.service".unit}
            test -e ${(configuration true).config.systemd.units."mdatp-spike.service".unit}
            touch "$out"
          '';
        ama-bytes = pkgs.runCommand "ama-original-bytes" {} ''
          cd ${ama.payload}
          sha256sum --check share/assembled-vendor.sha256
          touch "$out"
        '';
        mdatp-bytes = pkgs.runCommand "mdatp-original-bytes" {} ''
          cd ${mdatp.payload}
          md5sum --check share/vendor-control/md5sums
          touch "$out"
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
      };
    };
}
