# Implementation plan and current import boundary

Updated 2026-12-03 after reviewed runtime hardening. This supersedes the initial
FHS-only plan, not its no-bypass, licensing or default-off constraints. Current
status is [operations](06-operations.md); versioning is [ADR 0004](adrs/0004-upstream-versioned-source-releases.md).

## Implemented source scope

- Unchanged AMA and MDE payloads, x86_64-linux only, pinned anonymous vendor
  sources/hashes and fixed nixpkgs; no distro maintainer scripts/ELF/RPATH patches.
- Public `services.azureAgents` namespace, default-off combined module and aliases,
  explicit unsupported acknowledgement and runtime-only identity/onboarding paths.
- Hardened AMA preparation/drift receipts, real identity preflight, bounded native
  association failure, local CPU/memory/root-disk percentage/journal subsets and
  dependent-only live cache refresh. Host Telegraf uses an external compatible
  loader, not FHS rootfs or a host-wide AMA loader alias.
- Recommended experimental native-host Defender with real libelf/PAM dependencies,
  conventional interpreter, read-only original vendor bind and actual-host PAM
  inode alias. FHS remains explicitly diagnostic, not host real-time protection.
- Offline native-byte/library/mode/default-off tests, collector tests, real failed
  IMDS/preparation/drift/reboot VM and synthetic layout guard/cleanup VM. No CI
  licence/telemetry/protection simulation or Azure credentials.
- Human-reviewed discovery pin/changelog proposals and manual source release
  preparation; first owner-authorised Monitor/MDE r1 source cuts completed at
  `3a59b014889bdc136fa4e3caaf69de91896ab1b0`, then publication closed again.

## Tested matrix, not a support claim

One isolated NixOS 26.05 / Linux 6.18.63 x86_64 Azure experiment on 2026-12-03:

| Agent | Established locally/in the tested destination | Not established |
|---|---|---|
| AMA | Truthful Heartbeat, CPU/memory/root-disk percentage/journal, full module reboot, live DCR change, public 1.46.0-1610 ↔ 1.46.1-1628 cycle, removal and genuine missing-identity/association failures | All counters/DCRs/kernels/networks, capacity, safe unattended upgrades or vendor support |
| MDE native-host | Two distinct host EICAR downloads quarantined automatically, second after reboot; licensed/healthy with unchanged vendor-selected eBPF object | Sustained cloud EDR/lastSeen, Azure-resource/Defender for Cloud correlation, general host-protection assurance |

FHS host interception failures remain evidence against that mode. The cloud
process stimulus had a fixture error and a bounded query was empty; no end-to-end
EDR verdict follows. Local success does not mean protected. Vendor checks remain
intact and official AMA extension still rejects NixOS with exit 51.

## Import selection and deliberate differences

Only reviewed packaging, module, runtime and two offline VM test sources are
reused. No private lab/control-plane/operator scripts, evidence, estate names/IDs,
Bicep, onboarding data, native binaries or closures are imported. The lock baseline
is unchanged. Public defaults/API and runtime-disabled Monitor preinstallation
are retained; preinstallation now explicitly requires unsupported acknowledgement.

The prototype packaging analysis proposed a private-only new source repository.
That publication assumption is superseded by the owner's explicit public-source
import instruction: this existing public repository, clean-branch review and
public-safety gates are used instead. Its no-binary/cache/image, terms review,
unchanged-byte and experimental support boundaries still apply. Prototype null
package/FHS defaults are deliberately adapted to public package defaults and
recommended native-host mode, not silently advertised as vendor support.

## Remaining work and release authority

The first source pair was owner-authorised after merged green source, both real
dry runs and evidence review; future cuts require fresh authority and a reviewed
publication-gate change. Per-agent exact-native-version/rN tags snapshot
the entire flake; uncut changes coalesce in the first candidate. Do not invent a
new tag, signed publisher hash, redistribution grant or platform support entry.

Ask Microsoft about a supported standalone route, path/config discovery, durable
eligible release feed, signed hashes/key lifecycle, notifications and fetch/run/
unpack/cache/image terms; see [questions](09-microsoft-questions.md). Multi-mirror
pins are project-computed TOFU, not publisher-authenticated provenance.

The separate image-consumer draft remains unmerged and commit-pinned, following
its existing nixpkgs and keeping agents off by default. Later release-triggered
input PRs/provenance recording are proposals, not automatic image publication.
Any agent-bearing image or private/public cache needs separate owner/legal review.
