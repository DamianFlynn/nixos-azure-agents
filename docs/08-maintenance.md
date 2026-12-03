# 08 — Maintenance, upstream versions and source releases

## Version policy

Each agent has its own immutable source-release namespace:

| Agent | Exact upstream version mirrored | Example first tag |
|---|---|---|
| AMA | Native DEB/package version, including Microsoft's build suffix | `azure-monitor-agent-1.46.1-1628-r1` |
| Defender | Exact native package version, preserving leading zeroes | `mdatp-101.26101.0000-r1` |

AMA also has an extension/distribution version (`1.46.1` for the above package).
Notes and the manifest show **both**. The native version is chosen for tags because
it matches the binary package and existing Nix `version` attribute a Microsoft
engineer can inspect. Packaging revision `rN` is ours, not part of Microsoft's
version or the Nix package version. Tags contain no slash and work as flake refs.

Start at r1 for a new native upstream version; increment for recipe, shared module,
runtime or build-baseline changes to the same version **relative to the last
published point**. Unpublished edits coalesce into the pending candidate rather
than skipping revision numbers. A shared change affecting both agents needs both
revision fields reviewed. A new AMA extension carrying the
same native version increments r rather than pretending the native version moved.
`tools/release.py` parses numeric components and r numerically, preserves the exact
string for identity, and tests r9/r10 and upstream 1.46.9/1.46.10 ordering. Never use
plain lexicographic sorting across agents; GitHub's release list is publication
order, not a single combined agent-version stream.

Every tag pins **the entire flake**, not just its named agent. Notes and
`release-manifest.json` list all agent versions at that commit, each native package
identifier, extension version where relevant, project-computed archive hash,
packaging revision, evidence level/date, status, limitations and upgrade notes,
plus the flake's locked nixpkgs and exact source pin. Consumer `follows` can select
a different baseline. Versioned source is not vendor support or protection.

## Changelog and evidence

Keep `Unreleased` for repository-wide work. Under each agent, stage a `### <tag>`
entry with changes and upgrade notes. Headings are prepared source-version entries;
the Releases page determines actual publication. The release helper selects the
exact entry rather than scraping commits or private PR discussions. Do not invent
a publication date or tag to fill a heading.

`release/agents.json` is reviewed source metadata, checked against recipes and
actual evaluated package versions. New upstream proposals reset runtime status
to **not runtime tested** and preserve older evidence separately. A green build,
byte check, VM boot, anonymous evaluation or on-demand scan does not advance live
cloud lifecycle or Defender interception evidence. Do not silently refresh the
historical runtime test date when only packaging CI ran.

## Manual release workflow

Only a maintainer can dispatch `release.yml` on this repository's `main`:

```sh
gh workflow run release.yml --repo DamianFlynn/nixos-azure-agents --ref main \
  -f agent=azure-monitor-agent -f expected-version=1.46.1-1628 -f dry-run=true
```

A dry run performs the same repository/maintainer identity, exact main revision,
latest green CI, expected package version, next-unused-tag and live archive checks
and uploads **only notes and JSON**. It creates no tag/release. The JSON states the
publication gate and dry-run status. Run separately for the other agent to preview
its notes. Preflight requires successful source, package/VM and anonymous consumer
jobs on this exact main commit, not an earlier green commit or a failed rerun.

Real publication is additionally controlled by `publicationEnabled` in
`release/agents.json`, normally false. A temporary true value requires a reviewed
source change and explicit owner authority for the exact prepared tags; this is
not a workflow-input bypass. Close the gate after those authorised cuts and their
verification. Hardened runtime import and successful dry runs alone do not grant
publication authority. For the first pair, owner authority covers only Monitor
`azure-monitor-agent-1.46.1-1628-r1` followed by `mdatp-101.26101.0000-r1`.
Fresh exact-main CI and both dry runs are required after the enabling PR merges.

Before either preview or publication, all three AMA manifests must agree and the
pinned extension must still be listed in `Plugins`, never `InternalPlugins`.
Freshly stream two explicitly listed AMA archives. For MDE, resolve the exact
version from both explicitly configured official Ubuntu distribution indexes,
then stream both listed package URLs. Both agents' bytes must match the pinned
project hash; the table includes both regardless of which agent names the tag.
MDE feeds share a vendor/CDN trust domain; this is **not** independent signature
verification. Same-version hash mutation, missing listing or mirror disagreement
fails closed. No archive is attached or retained as a workflow artifact.

Preflight has read-only contents/actions permissions. Only the non-dry publication
job has contents write. It rechecks main/CI, atomically creates a previously absent
tag and creates a GitHub release with the generated notes and small manifest.
Forks and non-main dispatches cannot run it. Tags are never moved or deleted;
repository tag rules reject updates/deletion. If tag creation succeeds but release
creation fails, stop for manual investigation: do not delete/recreate the tag or
retry through a bypass. No vendor archives, binaries, closures, VM images or cache
assets are published; GitHub's automatic archives contain this source tree only.

## Upstream review proposals

Weekly/manual discovery on trusted main now prepares a **human-reviewed pin PR**:
version/hash updates, exact bundled AMA package identity/hash, release metadata,
new per-agent changelog entries and candidate tags. It still never merges,
releases or deploys automatically. [Acquisition](acquisition-and-updates.md) explains
the listed-channel/TOFU limits and fail-closed behaviour. Review terms/notices,
expiry, archive inventory, complete CI and separately authorised live runtime
coverage before accepting an upgrade. Never bless a same-version changed hash.

## Actions and dependency hygiene

SHA-pin actions and review dependency proposals; token defaults remain read-only.
Fork CI has no cloud/onboarding secrets, no persisted checkout credentials and no
vendor uploads. Discovery alone has scoped main-only contents/PR write; a bot pin
PR is not autoapproved and may need manually triggered checks. Source-release
artifacts are explicitly limited to notes/manifest, not package build outputs.

## Imported source history

Historical squash titles retain private-era PR suffixes. The old discussions and
runs did not transfer to the fresh public repository: numbers may be missing or
refer to unrelated new PRs. Historical plan text can also name private experiment
revisions not resolvable publicly. Use the self-contained guides and ADRs, not an
old suffix, as rationale.

## Consumer chain and later image work

A consumer can pin a published agent tag or an exact commit; see [how-to](04-how-to-use.md).
The first owner-authorised source pair is published at immutable commit
`3a59b014889bdc136fa4e3caaf69de91896ab1b0`:
[Monitor](https://github.com/DamianFlynn/nixos-azure-agents/releases/tag/azure-monitor-agent-1.46.1-1628-r1)
and [Defender](https://github.com/DamianFlynn/nixos-azure-agents/releases/tag/mdatp-101.26101.0000-r1).
The publication gate was enabled only for those two cuts and closed again.
The separate draft image integration should pin the published Monitor tag,
regenerate only the followed agent lock entry on hosted Linux, verify unchanged
nixpkgs/default-off/anonymous evaluation, and remain draft until its own separate
release/distribution gates are satisfied. Use manual `consumer-tag.yml` to check
either exact tag against its intended commit without credentials; it changes no
repository state and publishes nothing.

Future image work is a **proposal**, not implemented here: use a narrowly scoped
GitHub App release webhook (or image-owned polling job) to open an image-factory
input-update PR; never reuse the revoked deploy key or a broad PAT. Separately
record the agents-flake tag and resolved commit plus every agent's upstream
version, packaging revision and hash in image provenance and image release notes.
A source release does not authorise vendor-bearing image distribution.
