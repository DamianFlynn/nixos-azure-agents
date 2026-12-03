# 0004 — Per-agent upstream versions with immutable packaging revisions

- Status: Accepted
- Date: 2026-12-03
- Decision owner: Damian Flynn
- Supersedes: the metadata-only proposal restriction in [0003](0003-human-reviewed-discovery.md), not its human review or TOFU boundaries.

## Context and options

Consumers must identify Microsoft's exact payload version independently from our
packaging iterations. A single project semver conceals the upstream tuple; using
only the AMA extension version omits its native build suffix; changing the Nix
package version to append our revision would no longer mirror upstream exactly.
Slash-separated agent/version tags are less convenient as GitHub flake refs.

## Decision

Use `azure-monitor-agent-<native package version>-r<N>` and
`mdatp-<native package version>-r<N>`, preserving the native version string exactly.
For AMA the first candidate is `1.46.1-1628`, with extension `1.46.1` also shown in
notes. Defender retains `101.26101.0000` including leading zeroes. Nix package
`version` attributes remain the upstream versions; our r lives in release metadata
and tags. Parse numeric components/r numerically, not lexicographically.

Start a new native version at r1 and advance for packaging/runtime changes to an
existing native version. Shared changes require both agents' revisions considered.
Each tag is a full-flake snapshot, so notes/JSON always inventory every agent.
Maintain per-agent/tag changelog entries plus an Unreleased section.

Only a main-only maintainer dispatch may publish after exact green CI, expected
versions, unused next tag and fresh two-listed-source hash verification. The job
publishes source and small JSON only; immutable-tag rules prevent update/deletion.
A separate read-only dry run produces notes/manifest without creating refs.

Discovery may propose recipe pins, hashes, metadata and changelog entries, with
runtime evidence reset for new tuples; it never merges, releases or deploys.
MDE's two official distribution feeds share a vendor trust domain. All project
hashes remain project-computed, not publisher-authenticated signatures.

## Consequences and verification

Consumers can see upstream and packaging versions immediately, but must read the
all-agent inventory because one agent's tag also pins the other. Packaging tests
and anonymous evaluation do not establish protection or cloud lifecycle. History
and token permissions remain controlled; partial tag/release publication is a
manual incident, never permission to move/delete a tag.

Pure tests cover tag syntax/order, mismatches, next revisions, changelog selection,
mirror failure, CI identity and proposal evidence resets. Hosted CI additionally
checks actual Nix version attributes; hosted dry run verifies real sources and
renders both candidate releases. At the original decision, first real publication
was disabled until hardened Monitor import and explicit manager authorisation.

## Follow-up — first authorised pair, 2026-12-03

The owner authorised the Monitor and Defender r1 cuts after import and reviewed
evidence. A reviewed source PR temporarily enabled publication; fresh exact-main
CI and both live dry runs preceded sequential cuts at
`3a59b014889bdc136fa4e3caaf69de91896ab1b0`. Published tags are not moved/deleted;
the gate is closed again by reviewed source change. Anonymous hosted tag consumers
verify the exact source SHA/default-off/followed nixpkgs separately. No image
publication, vendor-support or endpoint-protection assurance follows.
