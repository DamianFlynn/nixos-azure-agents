# Try it and tell me where it breaks

This project is early, unofficial and tested on very little. Reports of success are as
valuable as bug reports. Pick the lowest-risk level you are comfortable with.

1. **Read only.** Skim the [README](../README.md) and [operations](06-operations.md). Spot an
   overclaim or an unclear step? Open an issue.
2. **No Azure.** Run the Azure-free checks listed in the README (Python tests and
   `nix flake check`). Report failures with your platform and Nix version.
3. **Disposable Azure VM, Monitor only.** Follow the [consumer guide](04-how-to-use.md) on a
   throwaway NixOS VM with its own workspace. Check actual rows arrive (Heartbeat, Perf,
   Syslog) before saying it works.
4. **Defender (optional, experimental).** Real-time interception failed in testing; only try on
   a disposable host with your own entitlement and report what you see honestly.

Report with the issue forms: "It worked for me" or "Bug report". Include the commit, NixOS
version and which level above you reached. **Never** include tokens, onboarding files,
tenant/subscription/workspace/host identifiers or diagnostic bundles; use placeholders.
Security issues go through [SECURITY.md](../SECURITY.md), not a public issue.
