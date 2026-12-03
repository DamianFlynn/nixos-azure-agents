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

## Maintainer responsibilities

Keep validation fork-safe, SHA-pin actions, minimise token permissions and reject
tracked generated/vendor outputs. Review full reachable history before source
publication; removing a file from the tip is not history cleanup. Preserve honest
limitations and publish coordinated fixes where feasible, without promising an
SLA or changing vendor terms.
