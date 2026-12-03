# Copied to a disposable directory by CI: every input is fetched anonymously.
{
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/f68407657ad294471eb4b2e65d193df26edf729f";
  inputs.azure-agents = {
    url = "github:DamianFlynn/nixos-azure-agents";
    inputs.nixpkgs.follows = "nixpkgs";
  };
  outputs = inputs@{ nixpkgs, ... }: {
    nixosConfigurations.consumer = nixpkgs.lib.nixosSystem {
      system = "x86_64-linux";
      modules = [
        inputs.azure-agents.nixosModules.default
        {
          system.stateVersion = "26.05";
          nixpkgs.config.allowUnfree = true;
          boot.loader.grub.enable = false;
          fileSystems."/" = { device = "/dev/vda"; fsType = "ext4"; };
        }
      ];
    };
  };
}
