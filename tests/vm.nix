{ module }:
{
  name = "unofficial-agents-no-azure";
  nodes = {
    disabled = { ... }: { imports = [ module ]; };
    onboarding = { pkgs, ... }: {
      imports = [ module ];
      services.azureAgents.defender = {
        enable = true;
        acknowledgeUnsupported = true;
        runtime = "fhs-diagnostic"; # Mock onboarding permissions only, never host protection.
        onboardingFile = "/run/test-onboarding.json";
        package = pkgs.writeShellScriptBin "mdatp-daemon" ''exec ${pkgs.coreutils}/bin/sleep infinity'';
      };
      systemd.services.mdatp-spike.wantedBy = pkgs.lib.mkForce [];
    };
  };
  testScript = ''
    start_all()
    disabled.wait_for_unit("multi-user.target")
    disabled.fail("systemctl cat mdatp-spike.service")
    disabled.fail("systemctl cat azuremonitor-coreagent-spike.service")
    onboarding.wait_for_unit("multi-user.target")
    onboarding.succeed("printf '%s' '{\"synthetic\":true}' > /run/test-onboarding.json; chmod 600 /run/test-onboarding.json")
    onboarding.succeed("systemctl start mdatp-spike.service")
    onboarding.wait_for_unit("mdatp-spike.service")
    onboarding.succeed("cmp /run/test-onboarding.json /etc/opt/microsoft/mdatp/mdatp_onboard.json")
    assert onboarding.succeed("stat -c '%a:%U:%G' /etc/opt/microsoft/mdatp/mdatp_onboard.json").strip() == "600:root:root"
    onboarding.succeed("systemctl stop mdatp-spike.service; rm /run/test-onboarding.json")
    onboarding.fail("systemctl start mdatp-spike.service")
  '';
}
