# Anonymous publisher-manifest discovery and update review

## Primary route: poll the real publisher manifests

Round-2 evidence corrects the earlier manual-only discovery position. The supported
reference VM's Azure Linux agent `ExtensionsConfig.xml` named three publisher
manifest URLs. Anonymous HTTPS reads of all three returned identical bytes:
SHA256 `ceaedd72c9320374073763e2586d03a39231cf028f7c7a89942c567731e8c370`,
76 published versions, newest `1.46.1` at observation time. No Azure credentials,
VM or subscription API is needed to poll these URLs once they are known.

Evidence source revision:
`652b2f1b38dc88b5cdf72914681d3ca7ce50842d` (image-factory spike), with
`VERSION-FEED.md` recording the channel distinction and preserved transport bytes. Reviewed round-2 files: `feed-reference-readback`,
`feed-anonymous-probe`, `feed-mirror-probes`, `feed-manifest-summary`,
`feed-arm-versions`, `feed-arm-version-detail` (JSON) and `publisher-manifest.xml`.
Private reference readback/ARM IDs/goal state are not copied into this repository.
The reduced fixture is independently reconstructed from public schema/entries.

`tools/ama-publisher-manifests.json` contains the exact three observed public
publisher URLs, not a naming formula. Review confirmed HTTPS, no user/password,
query/SAS/token/fragment, consumer subscription/tenant/resource identifiers or
consumer endpoints. Their opaque package-container GUID identifies Microsoft's
publisher package, not the consumer estate. Anonymous access was verified directly.
Arbitrary storage account names must never be guessed or reconstructed.

Weekly hosted `upstream-review.yml`:

1. Fetch every seeded manifest anonymously, with no redirects or Azure credentials;
   fail closed on unavailability or any SHA256 difference between the three.
2. Parse only published `Plugins/Plugin` entries, compare numeric versions and
   choose the newest **explicitly listed** version. Ignore `InternalPlugins`,
   cached history, speculative filenames and open-wrapper version signals.
3. Use complete archive URIs from that exact entry, never manufacture a host/URL;
   validate credential-free HTTPS publisher URI shape and select at least two
   distinct listed archive mirrors. If a URI format changes, stop for review.
4. Stream only that newest listed archive from those two mirrors on hosted CI,
   compute SHA256 in memory without saving archives, and fail if either fetch
   fails or the hashes differ. No archive in Git, caches, artifacts or release assets.
5. Record manifest URLs, manifest SHA256 computed by us, selected archive URIs,
   archive SHA256 **computed by us at discovery time**, provenance warning and UTC
   discovery time in `docs/upstream-observed.json` and the update PR body. Changed
   version/source/hash observations open a review PR; identical results retain the
   prior timestamp, avoiding weekly timestamp-only PRs. Branch dispatches validate
   discovery only; PR creation runs on main. MDE discovery still reads its official
   package index independently. No production package pins are changed by the bot.

## Hash meaning and rollout boundary

**The manifest contains no publisher-supplied archive hash or signature.** Our
computed hashes are not publisher-authenticated. This is **trust on first use**
for future candidate archives, based on HTTPS publisher feed and agreement between
mirrors, not a cryptographic publisher identity/signature chain. Mirror agreement
is not independent attestation. For `1.46.1`, the computed hash was additionally
matched against the package delivered by the official extension to a supported
reference VM (nested DEB and key binary equality); do not generalise that extra
reference verification to future versions.

An anonymously fetchable archive is not necessarily a currently offered release.
A `1.47.0` archive was fetchable and appears under **`InternalPlugins`**, but is
absent from public **`Plugins`** and its extension detail was not authorised in
the reference subscription. The bot must **not select, fetch or repin it** unless
current agreeing manifests later list it in public **`Plugins`**. No archive availability probing or Azure API permission
inference changes this rule. Feed listing also does not promise every region,
subscription or deployment channel can use a version: rollout semantics remain
an explicit uncertainty and human review requirement.

## Human review and fallback

Every update PR needs source/signature/licence/notice/expiry review, inventory,
hook/unit/dependency comparisons, pinned content verification and CI, followed by
separately approved Azure cold/reboot, DCR change, update/rollback and effective
feature/coverage evidence. Two repeatable upstream update cycles remain a release
gate. No bot auto-merge, image release, Azure deployment or legal-rights inference.

If all seeds disappear/change or schema/mirrors disagree, stop. The fallback is a
separately authorised supported reference running the official extension: inspect
WALA `ExtensionsConfig.xml` for its actual manifest URLs using approved Run Command;
inspect matching cached publisher XML under
`/var/lib/waagent/history/<goal-state-history>/Microsoft.Azure.Monitor.AzureMonitorLinuxAgent.manifest.xml`
for diagnostic comparison. Extract only public publisher URLs/version mappings,
not private goal state/settings/identity. Validate no credentials or private IDs,
fetch the newly observed manifest URLs anonymously, compare mirrors, and review
seed/schema changes in a PR. Do not silently use cached-only versions or guess URLs.
The previous baseline acquisition evidence is research revision
`7b8cff4b8c16a34a3bfbf766bf2d8905b2280dbc`, `STEP-3.md` acquisition points 1–5
and `PHASE-C.md` Design; it established the archive route but had not yet identified
the live public manifest locations. Round 2 establishes the automated primary route.

## Concrete Microsoft questions

Please document these public manifests as a durable acquisition contract: seed
URL discovery/retention, arbitrary mirror rotation, schema/architecture/channel
meaning, region/subscription rollout and withdrawal semantics, and how releases
are announced. Supply publisher-authenticated hashes/signatures and verification
guidance (currently absent), plus automated acquisition terms for independent
recipes. Public listing/download availability still does not grant redistribution
rights or supported NixOS status.
