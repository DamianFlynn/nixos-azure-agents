# 10 — Security and privacy boundaries

[SECURITY.md](../SECURITY.md) is the authoritative reporting and supported-version
policy. Use GitHub private vulnerability reporting, not a public issue or log
attachment, for vulnerabilities in this project's integration.

## Consumer responsibilities

- Keep tokens, onboarding contents, diagnostic bundles and real tenant/host data
  out of source, the Nix store, issue attachments and workflow logs.
- Assign only scenario-specific control-plane permissions; do not make a guest
  identity Contributor to compensate for a missing DCR association.
- Treat vendor state and telemetry as private. A runtime pathname does not make
  the underlying contents safe to publish.
- Check actual ingestion/protection independently; neither a running daemon nor
  the project's CI certifies endpoint security.
- Stop at platform, integrity or tamper refusal. Use a vendor-supported host when
  protection or vendor support is required.

## Host compatibility is not process confinement

Native Defender explicitly opts into a host-wide conventional glibc interpreter,
read-only vendor bind and actual-host PAM inode alias, with real libelf dependency.
These expand conventional host execution/visibility; they do not replace PAM
policy, alter vendor bytes or weaken kernel/licence/tamper checks. Foreign paths,
private namespaces and receipt drift refuse; normal stop cleans only owned items,
while abnormal shutdown/rollback can retain paths needing inspection. The vendor
moves processes to `/mde`, so unit-only accounting/limits are not complete.
AMA disk collection uses an external loader in host mounts without a global AMA
interpreter alias. Read [Monitor](adrs/0005-monitor-host-disk-collector.md) and
[Defender](adrs/0006-defender-native-host.md) ADRs before choosing these boundaries.

One isolated native-host local interception/eBPF pass including reboot does not
mean protected: sustained cloud EDR and Azure correlation are not validated.
FHS Defender remains diagnostics only and cannot provide host real-time protection.

## Maintainer responsibilities

Keep validation fork-safe, SHA-pin actions, minimise token permissions and reject
tracked generated/vendor outputs. Review full reachable history before source
publication; removing a file from the tip is not history cleanup. Preserve honest
limitations and publish coordinated fixes where feasible, without promising an
SLA or changing vendor terms.
