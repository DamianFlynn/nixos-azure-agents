# 08 — Maintenance and release

## Maintainer contract

Damian Flynn maintains this community project without a support SLA. There are
no published version tags at the time of this document. Releases, if introduced,
are source-only; do not attach native archives, Nix closures, VM images, caches
or diagnostic bundles. Maintain candid known limitations and vendor provenance.

## Upstream review

The weekly/manual discovery workflow runs trusted `main` only, with write access
limited to its metadata-PR job. It compares three public manifests, excludes
`InternalPlugins` and compares computed hashes from two archive mirrors. See
[acquisition](acquisition-and-updates.md) for precise trust and fallback limits.
A discovered version is not automatically adopted and PR automation does not
approve or merge changes.

For adoption, inspect terms and archive structure, pin source/hash, run all
checks, compare unchanged native bytes, review runtime scripts, and perform
separately authorised live validation. Record actual test boundaries in the
changelog and status docs. Never accept a changed hash merely because a build
fails, and never describe project-computed hashes as publisher-authenticated.

## Actions and dependency hygiene

Actions use reviewed commit SHAs; Dependabot proposes GitHub Actions updates.
Review both action identity and upstream changes rather than trusting a version
comment. CI needs `contents: read` only, receives no cloud secrets, does not upload
vendor outputs and disables checkout credential persistence. No privileged fork
code execution or auto-merge is configured. Discovery needs scoped contents/PR
write on trusted main; its bot PR will not automatically receive privileged
workflow execution, and maintainers may need to trigger checks separately.

## Changelog and ADR discipline

Add human-readable changes under `Unreleased`: Added, Changed, Fixed, Security
or Removed as appropriate. Record behaviour and limitations, not just file names.
When an authorised source-only release occurs, date its section and link the
reviewed commit/tag. Do not invent a release to satisfy a changelog format.
Use the [ADR template](adrs/template.md) for lasting decisions, assign the next
number and link it from the index. Supersede instead of rewriting history.

## Imported source history

Some historical squash commit titles contain plain PR-number suffixes. The
original private PR discussions and workflow runs are not part of this source
repository. Those suffixes remain in the accepted original commit messages;
GitHub may render a number as a link that is initially missing or later refers
to an unrelated public issue/PR. Do not treat it as the design rationale: use the
ADRs and self-contained documentation. Historical plan text can also name private
experiment revisions that are not resolvable in the public repository.

## Before any release

1. Confirm licensing and provenance; recheck source-only archive contents.
2. Re-run full CI, tracked-artifact gate, documentation links and history secret
   scan; inspect author/message metadata and newly introduced external links.
3. Verify branch rules, private vulnerability reporting and read-only Actions
   defaults on the actual public repository, not a similarly named archive.
4. Review status and unresolved risks; a release must not imply supported NixOS
   agents or reliable Defender protection.
5. Obtain explicit owner authority for tagging/publishing. This documentation is
   not that authority.
