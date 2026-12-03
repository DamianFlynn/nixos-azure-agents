# Real package + real module, no Azure credentials, no fake telemetry acceptance.
{ pkgs, ama }:
{
  name = "ama-offline-prerequisite-failure";
  nodes.machine = { ... }: {
    imports = [ ../modules/agents.nix ];
    services.azureAgents.monitor = {
      enable = true;
      acknowledgeUnsupported = true;
      package = ama;
      managedIdentityClientId = "00000000-0000-0000-0000-000000000000";
      configTimeoutSec = 10;
    };
    # Test fixture only: never contact the hosted runner's possible Azure IMDS.
    networking.firewall.extraCommands = "iptables -A OUTPUT -d 169.254.169.254 -j REJECT";
    virtualisation.memorySize = 2048;
    # Real QEMU SMBIOS fixture, not a forged Azure metadata service. QEMU omits
    # product_uuid without -uuid; preparation requires a stable hardware UUID.
    virtualisation.qemu.options = [ "-uuid" "00000000-0000-0000-0000-000000000001" ];
  };
  testScript = ''
    # The driver otherwise adds -no-reboot: Ctrl+Alt+Delete would exit QEMU,
    # not test a module boot. Use its documented real-reboot mode.
    machine.start(allow_reboot=True)
    machine.wait_for_unit("multi-user.target")
    machine.wait_until_succeeds("systemctl is-failed azuremonitor-coreagent-spike.service")
    machine.succeed("journalctl -u azuremonitor-coreagent-spike | grep 'AMA prerequisite: IMDS unavailable'")
    assert machine.succeed("systemctl show azuremonitor-coreagent-spike -p NRestarts --value").strip() == "0"
    machine.fail("systemctl is-active azuremonitoragent-spike.service")
    machine.succeed("test ! -e /etc/opt/microsoft/azuremonitoragent/default")
    # Exercise account/path/hash preparation separately, without bypassing the
    # actual service's failed IMDS gate or starting any vendor collector.
    machine.succeed("${pkgs.runtimeShell} ${../runtime/bootstrap-ama.sh} ${ama} ${ama.payload} 00000000-0000-0000-0000-000000000000 prepare")
    machine.succeed("test $(stat -c %a /etc/opt/microsoft/azuremonitoragent/default) = 400")
    machine.succeed("${pkgs.runtimeShell} ${../runtime/bootstrap-ama.sh} ${ama} ${ama.payload} 00000000-0000-0000-0000-000000000000 prepare")
    # The versioned vendor XML is managed, not an excuse to hide real drift.
    machine.succeed("printf 'unexpected-local-drift\\n' > /etc/opt/microsoft/azuremonitoragent/mdsd.xml")
    code, _ = machine.execute("${pkgs.runtimeShell} ${../runtime/bootstrap-ama.sh} ${ama} ${ama.payload} 00000000-0000-0000-0000-000000000000 prepare")
    assert code == 78
    machine.succeed("grep -qx unexpected-local-drift /etc/opt/microsoft/azuremonitoragent/mdsd.xml")
    machine.succeed("cp ${ama.payload}/share/vendor-deb-root/etc/opt/microsoft/azuremonitoragent/mdsd.xml /etc/opt/microsoft/azuremonitoragent/mdsd.xml")
    machine.reboot()
    machine.wait_for_unit("multi-user.target")
    machine.wait_until_succeeds("systemctl is-failed azuremonitor-coreagent-spike.service")
    assert machine.succeed("systemctl show azuremonitor-coreagent-spike -p NRestarts --value").strip() == "0"
  '';
}
