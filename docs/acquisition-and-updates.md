# Anonymous acquisition and human-reviewed upstream proposals

## AMA: public publisher channel

`tools/ama-publisher-manifests.json` lists three actual public regional publisher
manifest URLs. Require identical bytes from all three, parse only `Plugins/Plugin`
and select only an explicitly listed version. `InternalPlugins`, cached history,
guessed hosts/filenames and version-substituted archive URLs are never eligible.
The opaque container identifies vendor distribution, not a consumer estate.

Discovery chooses the newest public extension version numerically and streams two
complete archive URIs listed for that version on distinct hosts. Project-computed
SHA256 values must agree. No publisher-authenticated digest/signature is supplied
by that manifest: mirror agreement is TOFU within the vendor's infrastructure.
A public download or fixed hash is not a redistribution grant.

## Defender: two listed official distribution feeds

`release/agents.json` explicitly configures Microsoft's Ubuntu 24.04 and 22.04
production package indexes and their base URLs. Read package `mdatp`, architecture
`amd64`, exact version and `Filename`; do not manufacture a guessed archive URL.
For new-version proposals both feeds must agree on their newest version and index
hash, and two streamed packages must match each other and that hash. Release
verification resolves the pinned exact version rather than requiring it to remain
newest. The feeds share a vendor/CDN trust domain, not independent signatures.

## From discovery to a proposal

The main-only weekly/manual workflow first records public observations, retaining
the existing timestamp for unchanged AMA findings to avoid empty timestamp PRs.
`tools/propose-update.py` then prepares new package pins when warranted:

1. Reuse the agreeing AMA observation or require MDE feed agreement.
2. For a new AMA extension, inspect only a disposable hosted copy of the listed
   archive, rechecking its hash; identify the single bundled native DEB, compare
   filename and package Version, compute its nested hash and discard scratch.
   No vendor code/maintainer scripts run and no binary is uploaded.
3. Propose exact recipe version/source/hash changes and matching release metadata.
   Reset runtime evidence for a new tuple; preserve earlier evidence as historical.
4. Add the per-agent versioned changelog entry and candidate tag to the PR body.
   A new native version starts r1; a changed extension with the same native package
   advances the packaging revision.
5. Require human licensing/provenance, byte-integrity, full CI and actual runtime
   review before merging. Never auto-merge, tag, release, deploy or claim protection.

Same-version hash mutation, malformed schema, missing listing, disagreeing mirrors
or changed recipe layout fails closed, rather than automatically blessing new
bytes. All binary streaming/temporary inspection is restricted to hosted Actions;
local tests use independently reconstructed synthetic fixtures.

## Adoption, releases and fallback

Review expiry, terms/notices, native integrity, inventory/hooks and evidence for
cold boot, DCR changes, upgrades, rollback and effective protection. Builds and
on-demand scans do not establish Defender real-time interception. One isolated
native-host test passed local interception/eBPF including reboot; cloud EDR
freshness and Azure correlation are not validated, and new tuples do not inherit
that runtime pass. FHS remains diagnostics only. Versioned source releases require a separate maintainer dispatch and all
[release gates](08-maintenance.md); discovery never grants release authority.

If anonymous public-channel evidence is unavailable or inconsistent, stop the
scheduled proposal. A separately authorised supported-VM readback can provide
manual diagnostic evidence, but private goal state, ARM IDs, tokens, logs and
onboarding data must not be copied into this repository or CI. Do not retain
Azure credentials simply to make the weekly job succeed.
