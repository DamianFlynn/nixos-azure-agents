# Contributing

This is an unsupported community experiment maintained by Damian Flynn, not a
Microsoft product or support channel. Contributions must preserve truthful
status, native bytes, licence boundaries and explicit default-off activation.
Read the [contribution guide](docs/07-contributing.md) before opening a PR.

- Use small, reviewable branches and pull requests; no direct pushes to `main`.
- Include tests, a changelog entry and documentation. Record lasting design
  changes in an ADR. Never change an existing ADR's historical decision silently.
- Keep Nix package versions equal to upstream. After a published point, bump the
  affected agent's packaging revision for recipe/module/runtime/baseline changes;
  review both revisions for shared changes. Add the exact per-agent/tag changelog
  entry and run `python3 tools/release.py validate` plus release unit tests.
- No vendor archives, binaries, caches, live credentials, onboarding files,
  diagnostic bundles or real estate data in commits, fixtures, PRs or issues.
- No distro spoofing, licence/tamper/integrity bypasses or invented success claims.
- Report vulnerabilities through [SECURITY.md](SECURITY.md), not public issues.
- Follow the [code of conduct](CODE_OF_CONDUCT.md). No CLA or licence-rights
  transfer is requested; submit only material you are authorised to contribute
  under the repository's MIT licence. Vendor terms remain separate.

Use [issues](https://github.com/DamianFlynn/nixos-azure-agents/issues) for sanitised
bugs and feature proposals. There is no support SLA and no guarantee of review
or compatibility with future native agents.
