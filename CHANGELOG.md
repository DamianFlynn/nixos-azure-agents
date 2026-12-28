# Changelog

Entries are grouped by agent and exact source-release tag. A heading is a prepared
versioned entry, **not proof that a tag/release exists**; the Releases page is the
publication record. No release is cut automatically. Original code is MIT; native
agents remain under their vendor terms. Every agent tag pins the whole flake.

## Unreleased

### Repository and release tooling

- Indexed reader guides, arc42 architecture, ADRs, security/support/conduct policies,
  issue/PR templates, CODEOWNERS and one inspected decorative illustration.
- Fork-safe read-only validation, tracked-artifact/local-path/history gates,
  Gitleaks and SHA-pinned Actions dependency review proposals.
- Anonymous hosted consumer evaluation of the public source URL with both agents
  default off and its nixpkgs following the consumer baseline.
- Manual per-agent source-release preparation with exact upstream/package versions,
  monotonic packaging revisions, green-main CI, unused immutable tags and fresh
  dual-source archive hash verification; source notes and JSON manifest only.
- Hardened Monitor/native Defender runtime sources and offline tests are now
  included. The first owner-authorised Monitor/MDE r1 source pair was cut from
  `3a59b014889bdc136fa4e3caaf69de91896ab1b0`; publication is closed again after
  verification. Import/dry runs alone never grant further release/image authority.

## azure-monitor-agent

### azure-monitor-agent-1.47.0-1644-r1

- Propose upstream `1.47.0-1644` with project-computed archive SHA256 `dfbe431f0b9a538539b47997f321f7c97b71c9170d2bb996d34588332c84e003` after two explicitly listed downloads agreed.
- Not publisher-authenticated; human licence/provenance, CI, lifecycle and actual protection review required before merge/release.
- Prior runtime evidence is not transferred to the proposed version. Keep both agents default off and test rollback separately.

### azure-monitor-agent-1.46.1-1628-r1

#### Added
- Source-only packaging of unchanged AMA extension archive 1.46.1 containing
  native package `azuremonitoragent_1.46.1-1628_x86_64.deb`.
- Independent FHS core/launcher and explicit default-off NixOS integration,
  real system/UAMI identity preflight and narrow CPU/memory/root-disk percentage
  gauges plus journal collection; bounded association failure, drift receipts and
  DCR refresh without blanket CoreAgent restart.
- Unchanged vendor Telegraf runs through an external loader in the host mount
  namespace for physical-root disk accounting, not an FHS synthetic root.
- Native-byte, evaluation, collector, discovery and offline Linux/KVM checks.

#### Status and upgrade notes
- One isolated NixOS 26.05 / Linux 6.18.63 x86_64 Azure test on 2026-12-03 passed
  full module reboot, actual Heartbeat/CPU/memory/root-disk/journal ingestion,
  live DCR change, public 1.46.0-1610 ↔ 1.46.1-1628 cycle, removal and genuine
  missing-identity/association failures. The manager also confirmed both versions'
  real NixOS heartbeats; no estate evidence is included here.
- Not every DCR/counter, kernel, network, fleet capacity or unattended upgrade is
  validated. Removal retains mutable state/store paths; it is not offboarding.
- Review identity/DCR prerequisites and terms; preserve a prior generation and
  repeat actual ingestion and mutable-state rollback checks on your baseline.

## mdatp

### mdatp-101.26102.0001-r1

- Propose upstream `101.26102.0001` with project-computed archive SHA256 `455df6f4f38b89c1b443c4153d55532a7e4c5a6b4138729a808b42b7633f2e3e` after two explicitly listed downloads agreed.
- Not publisher-authenticated; human licence/provenance, CI, lifecycle and actual protection review required before merge/release.
- Prior runtime evidence is not transferred to the proposed version. Keep both agents default off and test rollback separately.

### mdatp-101.26101.0000-r1

#### Added
- Recommended experimental native-host mode, separate from FHS diagnostics-only
  mode, with unchanged native bytes and explicitly acknowledged host-wide ABI
  layout: conventional glibc interpreter, read-only vendor bind and actual-host
  PAM library alias; normal libelf dependency, no PAM implementation substitute.
- Root-only runtime onboarding, default-off mode evaluation, native library/byte
  checks and offline synthetic layout ownership/drift/cleanup VM tests.

#### Status and upgrade notes
- In one isolated NixOS 26.05 / Linux 6.18.63 x86_64 Azure test on 2026-12-03,
  native-host mode automatically quarantined two distinct host EICAR downloads
  before read/custom scan, the second after full reboot; licensed/healthy with
  vendor-selected unchanged eBPF object. All 364 original MD5 entries matched.
- **Cloud EDR freshness and Azure-resource correlation are not validated:**
  lastSeen did not advance, a bounded hunting query returned nothing and the
  process stimulus had a fixture error; no Defender for Cloud linkage established.
- Earlier FHS host-interception failures remain evidence against that mode; it is
  diagnostics only. Local native success does not mean the host is protected.
- Review host-wide loader/PAM ownership, entitlement/expiry, startup warnings,
  kernel compatibility, real interception and cloud reporting separately. Normal
  stop removes only owned aliases; rollback/abnormal shutdown needs inspection.
  Use a supported host when protection or vendor support is required.
