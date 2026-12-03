# 06 — Operations, evidence and troubleshooting

## Evidence boundary — 2026-12-03

One isolated **NixOS 26.05 / Linux 6.18.63 / x86_64 Azure** experiment established:

| Area | Observed result | Not inferred |
|---|---|---|
| AMA | Truthful NixOS Heartbeat; CPU, memory, physical-root-disk percentage and journal ingestion; full module reboot; actual live DCR change without CoreAgent restart; public 1.46.0-1610 ↔ 1.46.1-1628 cycle; removal and missing-identity/association failure cases | Every counter/DCR/kernel/network, fleet capacity or unattended-safe upgrades |
| MDE native-host | Two distinct host EICAR downloads quarantined automatically before any read/custom scan, second after reboot; licensed/healthy, updated definitions, vendor-selected unchanged eBPF object | A general claim that the host is protected, lossless/full EDR or supported platform |
| Cloud EDR / Azure correlation | Not validated: lastSeen did not advance, bounded hunting query returned no tagged events, process stimulus had a fixture error; no Defender for Cloud linkage | Sustained reporting, ingestion SLA, or conclusive absence of sensor events |

Earlier FHS sensor processes missed host interception despite healthy/licensed
status. **FHS is diagnostics only**, not the recommended host sensor mode. Native
host success depended on normal libelf resolution and discovery of the actual
host PAM library at the vendor's fixed path, not changed vendor bytes or security
weakening. All 364 original MDE manifest entries matched. SDK warnings, drops and
brief unhealthy/unavailable startup states remain observations, not deleted errors.

The tested AMA DCR was restored to its earlier CPU-only baseline after the wider
profile experiment. Earlier memory/disk evidence is not a claim that every final
cache contains all gauges. The manager also independently confirmed real NixOS
heartbeats under both public AMA versions.

Hosted CI uses no Azure credentials, live onboarding or fake telemetry acceptance.
It checks bytes, modes, normal native library resolution, generators, genuine
offline IMDS failure, preparation/drift/reboot and synthetic layout ownership.
It is not a new live cloud test or endpoint-protection certification.

## Diagnostic order

1. Verify evaluated opt-in, unsupported acknowledgement, package/mode, kernel and
   host-wide [compatibility implications](adrs/0006-defender-native-host.md).
2. Check actual assigned system/UAMI identity and IMDS reachability. Never print
   tokens, onboarding contents or response bodies into shared logs.
3. Check actual VM DCR association, source subset, destination/DCE, outbound
   TLS/DNS and scoped control-plane permissions; do not guess broad guest roles.
4. Review named units and their first failure. Unknown base-XML drift, missing
   identity or missing native association/config cache fails closed (exit 78,
   no retry storm); preserve the diagnostic rather than forcing a restart loop.
5. Check fresh destination rows separately from active processes/generated files.
6. For native MDE, observe bounded readiness, normal libelf/PAM resolution, real
   eBPF health and independently authorised actual interception, then cloud EDR
   freshness/correlation separately. Never repeat malware until it appears to pass.

## Common failures

| Symptom | Next check |
|---|---|
| Assertion | Explicit acknowledgement; real UUID/runtime path; matching native package/mode; fixed environment path |
| Extension exit 51 | Expected unsupported-platform rejection; this project does not run/patch that installer |
| No native DCR cache | Actual association, selected identity, endpoint/connectivity/permissions; bounded failure is intentional |
| Wrong root-disk gauge | Host Telegraf external loader/namespace, not FHS root or a fabricated `/host` prefix |
| Missing Perf/Syslog | Actual DCR plus local sources/facilities, supported percentage mapping and destination query |
| Native layout refuses | Foreign mount/PAM inode, receipt drift or private mount namespace; inspect ownership, do not overwrite |
| MDE eBPF inactive | Observe bounded startup; real libelf, actual host PAM path, real kernel data; stop on genuine native refusal |
| Cloud lastSeen/hunting gap | Unvalidated separately; do not label local AV success cloud EDR or add roles/consent blindly |
| Integrity/tamper/hash mismatch | Stop; compare originals/provenance, do not patch bytes or bless a new hash |

## Update, rollback, removal

Keep a prior generation and test your exact baseline. The isolated public AMA
cycle and removal passed bounded checks, not all future upgrades. Native cache
refresh restarts changed collectors, not the entire CoreAgent tree. Removing the
module stopped its units/processes and bounded closed queries had no rows; this
is not an ingestion-latency guarantee.

Nix rollback does not undo mutable configuration, onboarding or definitions.
Normal native-MDE stop validates ownership before unbinding/removing its owned
PAM alias; it never deletes a foreign replacement. Abnormal shutdown or offline
rollback can retain paths/receipts requiring operator inspection. The conventional
glibc interpreter is managed declaratively and can conflict with another owner.
Vendor processes move to `/mde`; systemd unit-only resource limits/accounting must
not be advertised as complete sensor confinement.

Disable/rebuild to stop activation. Mutable state/store outputs deliberately
remain for review/rollback; offboarding, credential erasure and resource teardown
are separate operator-controlled procedures. No automatic security-policy,
behavior/network prevention or tamper-management change is made by this module.

## FAQ

**Supported by Microsoft?** No; use a supported host when contractual support or
endpoint protection is required. Native-byte integrity does not expand support.

**Does local success mean protected?** No. It is one isolated test; sustained cloud
EDR and Azure-resource correlation are not validated, nor are all kernels/policies.

**Creates DCR/identity/roles?** No. No workspace key or broad guest role was needed
for the tested association pipeline; requirements vary by destination.

**May I publish images/caches?** Not on this repository's MIT licence. Vendor
fetch/run/unpack/redistribution/cache terms require separate owner/vendor review.

**Does discovery upgrade production?** No. It proposes reviewed pins/changelog with
new tuples not runtime tested; it never auto-merges, releases or deploys.
