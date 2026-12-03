# Changelog

Human-readable changes. No versioned release has been tagged; dates below mark
work, not a promise of supported software. Original code is MIT; native agents
retain separate vendor terms.

## Unreleased

### Added
- Source-only x86_64-linux AMA and experimental Defender packages, FHS wrappers,
  default-off NixOS module aliases and overlay.
- Evaluation, unchanged-byte, DCR collector, discovery and Linux/KVM VM checks.
- Public-channel AMA discovery using three agreeing manifests and two streamed
  archive hashes, with metadata-only human review PRs.
- Indexed documentation, arc42 architecture, ADRs, contributor workflow, security
  and support policies, issue/PR templates, and one generated README illustration.
- Tracked-artifact gate, documentation-link check, full-history secret-scan job
  and GitHub Actions dependency review proposals.
- Hosted consumer evaluation using the public GitHub URL with access tokens,
  netrc and interactive Git credentials disabled; both agents remain default off.

### Changed
- Documentation explicitly separates tested AMA ingestion from unproven lifecycle
  coverage and Defender onboarding/on-demand success from failed real-time
  interception and uninitialised eBPF.
- Hardened workflow credential persistence and trusted-main discovery permissions.

### Security
- Reject tracked bytecode, vendor archives/binaries and common generated outputs;
  use fork-safe read-only validation without Azure credentials or binary uploads.
- Document runtime-only private onboarding and no platform/integrity/tamper bypass.
