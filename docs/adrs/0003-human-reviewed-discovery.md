# 0003 — Human-reviewed public-channel discovery

- Status: Superseded in part by [0004](0004-upstream-versioned-source-releases.md): discovery may propose pins/changelog; human adoption and TOFU boundaries remain.
- Date: 2026-12-03
- Decision owner: Damian Flynn

## Context and options

New public AMA versions must be discoverable without retaining customer Azure
credentials in CI. A guessed single mirror, private `InternalPlugins` entry or
manifest without a publisher digest is not sufficient release authority.

## Decision

Require agreement from three explicitly listed public manifests; use only
`Plugins`. Stream the newest listed public archive from two explicit mirrors
and require matching SHA256 values computed by this project. Create a metadata-
only PR for human review, never a package-pin change or automatic rollout.
Fail closed on unavailable, malformed or inconsistent observations.

## Consequences and verification

Agreement improves reproducibility but is still TOFU within vendor distribution,
not an independently authenticated publisher digest. Discovery tests cover
channel selection, disagreement and hash semantics. A maintainer reviews terms,
source pins, native bytes and runtime evidence before adoption. A supported-VM
readback remains a manual fallback, not a credentialed scheduled workflow.
See [acquisition and updates](../acquisition-and-updates.md).
