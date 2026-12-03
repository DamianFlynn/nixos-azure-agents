# Test OUR layout/ownership code only. Synthetic text fixture, NO Microsoft
# program execution, onboarding, license claims, telemetry or fake endpoints.
{ pkgs }:
let
  payload = pkgs.runCommand "not-vendor-offline-layout-fixture" {} ''
    mkdir -p "$out/opt/microsoft/mdatp/sbin" "$out/share/vendor-control"
    printf 'synthetic layout fixture, never executed\n' > "$out/opt/microsoft/mdatp/sbin/wdavdaemon"
    cd "$out"
    md5sum opt/microsoft/mdatp/sbin/wdavdaemon > share/vendor-control/md5sums
  '';
  helper = pkgs.writeShellScript "test-native-layout" (builtins.readFile ../runtime/mdatp-native-layout.sh);
  pam = "${pkgs.pam}/lib/libpam.so.0";
in {
  name = "mde-native-layout-offline";
  nodes.machine = { ... }: {
    environment.systemPackages = [ pkgs.coreutils pkgs.util-linux ];
    virtualisation.memorySize = 1024;
  };
  testScript = ''
    machine.start(allow_reboot=True)
    machine.wait_for_unit("multi-user.target")
    start = "${helper} start ${payload} ${pam}"
    stop = "${helper} stop ${payload} ${pam}"
    target = "/usr/lib/x86_64-linux-gnu/libpam.so.0"
    machine.succeed(start)
    machine.succeed(start)
    machine.succeed("test " + target + " -ef ${pam}")
    machine.fail("touch /opt/microsoft/mdatp/should-be-read-only")
    machine.fail("unshare -m -- " + start)
    # Genuine fixture drift must be REFUSED, not silently normalised/removed.
    machine.succeed("rm " + target + "; ln -s /etc/passwd " + target)
    machine.fail(stop)
    machine.succeed("mountpoint -q /opt/microsoft/mdatp; test $(readlink " + target + ") = /etc/passwd")
    machine.succeed("rm " + target + "; ln -s ${pam} " + target)
    machine.succeed(stop)
    machine.fail("mountpoint -q /opt/microsoft/mdatp")
    machine.fail("test -e " + target)
    machine.succeed("printf 'foreign fixture' > " + target)
    machine.fail(start)
    machine.succeed("grep -Fx 'foreign fixture' " + target + "; rm " + target)
    machine.succeed("mkdir -p /opt/microsoft/mdatp; mount -t tmpfs none /opt/microsoft/mdatp")
    machine.fail(start)
    machine.succeed("mountpoint -q /opt/microsoft/mdatp; umount /opt/microsoft/mdatp")
  '';
}
