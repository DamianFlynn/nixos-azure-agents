# 06 — Operations, evidence and troubleshooting

## Evidence boundary (2026-12-03)

Monitor produced truthful NixOS Heartbeat, real CPU Perf and user/daemon Syslog
in a controlled Azure runtime test using unchanged native bytes. That result is
not a claim for every DCR, kernel, network topology or packaging lifecycle.
Declarative cold boot, broader collectors, live DCR changes and update/rollback
still need independent end-to-end coverage. Scheduled configuration refresh exists
in code; its existence alone is not evidence that every DCR change works.

Defender onboards, licenses, updates definitions and scans on demand in the
original tests. Real-time interception failed twice; the eBPF collector was not
initialised. An additional investigation is pending. **Do not describe this as
working host protection, even if a daemon is active or an on-demand scan passes.**

Hosted CI exercises evaluation, unchanged-byte checks, generators and a Linux
VM. It uses no Azure credentials or live onboarding and does not establish cloud
ingestion, cold-boot Azure readiness or endpoint protection.

## Diagnostic order

1. Check your evaluated opt-in and unsupported acknowledgement, architecture and
   package pins. For runtime-disabled images, verify the host controller's consent
   and identity validation rather than enabling units blindly.
2. Check the real identity file, VM identity assignment and IMDS reachability.
   Never print tokens or onboarding contents to a shared terminal or CI log.
3. Check DCR association to the actual VM, destination/DCE, outbound TLS/DNS and
   scoped control-plane permissions. Avoid granting broad guest roles as a fix.
4. Review the named units with `systemctl status` and `journalctl -u UNIT`.
   Inspect generated collector configuration locally. Remove identifying fields
   before sharing even small excerpts.
5. Verify fresh data at the real destination. A status line or generated file
   proves neither successful upload nor correct contents.
6. For Defender, distinguish onboarding/licensing/definition/scan results from
   kernel/eBPF and actual real-time interception. Preserve an honest failure.

## Common failures

| Symptom | Next check |
|---|---|
| Module assertion | Explicit acknowledgement; real UUID or valid runtime pathname; fixed environment path |
| Vendor extension exit 51 | Expected unsupported-platform rejection; this project does not use or patch that installer |
| No DCR cache / collector timeout | Real VM association, identity and configuration connectivity |
| No Perf/Syslog | Actual selected DCR streams and supported narrow generator profile; destination query |
| Vendor integrity/tamper error | Stop; compare originals and report sanitised evidence, do not patch bytes |
| Defender eBPF inactive | Known unresolved failure; use a supported host for protection |
| Download hash mismatch | Fail closed; investigate provenance and mirror agreement, do not accept a guessed hash |

## Updates and rollback

Review [discovery](acquisition-and-updates.md) and [maintenance](08-maintenance.md).
Pin a reviewed input and keep the prior system generation. Test package and
module changes in an isolated VM, verify actual telemetry, and separately test
rollback. A NixOS generation rollback does **not** necessarily reverse mutable
vendor state, onboarding or definitions. Disable the modules/controller and
rebuild to stop activation; state deletion or offboarding is a separate,
operator-controlled vendor procedure. Do not promise unattended safe upgrades.

## FAQ

**Is this supported by Microsoft?** No. Neither this project nor unchanged
binaries expand Microsoft's supported distribution list.

**Can I rely on Defender protection?** Not on this evidence. Real-time
interception failed; running and onboarded is insufficient.

**Does the flake create my DCR or identities?** No; provision those separately.

**Do I need workspace keys or broad guest roles?** Not in the tested identity
pipeline. Use the precise current service requirements for your scenario.

**Can I publish an image containing the agents?** Not based on this repository's
MIT licence. Obtain a separate rights review for vendor binaries and images.

**Why no binaries or cache?** Conservative licensing and provenance boundaries;
consumers acquire the upstream software themselves.

**Does a discovery PR upgrade production?** No. It may now propose package pins,
release metadata and changelog entries, with new tuples marked not runtime tested;
it never auto-merges, releases or deploys. Review the actual diff and evidence.
