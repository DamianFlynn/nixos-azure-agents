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
- First real publication remains disabled pending the hardened Monitor module
  import and explicit manager authorisation; dry-run previews create no tag.

## azure-monitor-agent

### azure-monitor-agent-1.46.1-1628-r1

#### Added
- Source-only packaging of unchanged AMA extension archive 1.46.1 containing
  native package `azuremonitoragent_1.46.1-1628_x86_64.deb`.
- Independent FHS launcher and explicit default-off NixOS integration, real VM
  identity selection and narrow DCR-to-CPU/journal collector generation.
- Native-byte, evaluation, collector, discovery and Linux/KVM VM checks.

#### Status and upgrade notes
- Isolated Azure testing on 2026-12-03 produced truthful NixOS Heartbeat, real CPU
  Perf and user/daemon Syslog ingestion. This is not a full declarative lifecycle pass.
- Cold boot, live DCR change, broader collectors and update/rollback remain unproven.
- Review identity/DCR prerequisites and vendor terms; retain a prior generation,
  validate destination data and separately test mutable-state rollback.

## mdatp

### mdatp-101.26101.0000-r1

#### Added
- Source-only unchanged Defender native package with FHS wrappers and separately
  opted-in NixOS service; private onboarding is a root-only runtime input.
- Native-byte, default-off evaluation and mock-onboarding VM checks.

#### Status and upgrade notes
- Isolated testing on 2026-12-03 established onboarding/licensing, definition
  updates and on-demand scans, **not** reliable protection.
- Real-time interception failed twice; eBPF did not initialise. No effective
  host protection or Azure-resource correlation is established.
- Review entitlement/expiry, kernel compatibility and effective interception.
  Use a supported host when endpoint protection or vendor support is required.
