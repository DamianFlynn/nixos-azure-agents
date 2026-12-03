# Full AMA acquisition and update discovery

The anonymous 1.46.1 **archive** is not a manifest URL or a version feed.
Evidence reviewed: research baseline `7b8cff4b8c16a34a3bfbf766bf2d8905b2280dbc`,
`STEP-3.md`, section “Authoritative full AMA acquisition”, points 1–5, and
`PHASE-C.md`, Design. These notes describe reading the supported reference VM's
cached publisher manifest through approved Azure Run Command. The local path was:

`/var/lib/waagent/history/<goal-state-history>/Microsoft.Azure.Monitor.AzureMonitorLinuxAgent.manifest.xml`

The manifest supplied a package URI for handler 1.46.1. The archive contained
`packages/azuremonitoragent_1.46.1-1628_x86_64.deb` and additional CoreAgent and
launcher components; downloading the archive anonymously and comparing its nested
DEB/main binaries with the reference succeeded. The pinned fetch recipe retains
the exact public publisher URI and hashes. Opaque identifiers in that URI belong
to the publisher's package storage, not a consumer estate.

The reviewed evidence does **not** establish a stable public manifest URL, its
cross-region availability, whether it enumerates all versions, or a supported
public feed. The cached XML itself/full goal state is not part of this public-safe
repository. Do not equate public archive access with public manifest discovery,
claim that we polled a feed, invent a manifest URL, or substitute version strings
in an old blob URL. Blob retention is not guaranteed; hash mismatch fails closed.

## Human procedure for the next AMA version

1. With separate owner permission and budget, use an existing supported reference
   VM running the official AzureMonitorLinuxAgent extension. Do not deploy a VM
   or enable an extension as a side effect of this repository's CI.
2. Record actual handler/package versions. Through approved authenticated Run
   Command, inspect the matching cached publisher manifest in WALA goal-state
   history. Extract only the handler-version/package-URI mapping, not private goal
   state, identity or extension settings. If absent or ambiguous, stop and ask the
   publisher rather than guess.
3. Verify the selected URI is a credential-free HTTPS publisher source, not a
   SAS/private URL. Read the actual manifest entries; do not assume naming rules,
   permanent URLs or uniform regions. Fetch on an approved Linux build host.
4. Verify provenance/signature chain where supplied, archive SHA256, nested DEB
   SHA256 and original file inventories, comparing against the actual reference.
   Review notices, terms, hooks/dependencies and expiry before changing pins.
5. Run CI and separately approved Azure cold/reboot, DCR change, update/rollback
   and ingestion checks. Record truthful OS identity and limitations. No binary
   release assets/cache. Two upstream update cycles remain a community release gate.

Weekly automation discovers MDE versions from Microsoft's package index and open
AMA wrapper version changes. Wrapper metadata is **only a signal**, not the full
production AMA version (the baseline wrapper version differed from handler
1.46.1). Consequently it cannot reliably open a PR for every full AMA release;
full AMA discovery remains explicitly human-gated pending an authoritative feed.

Concrete Microsoft request: publish a stable, documented, anonymously readable,
signed full-AMA version/package manifest with architecture/region/channel metadata,
checksums, signature verification guidance, retention guarantees and acquisition
terms suitable for independent fetch recipes. Clarify whether the current WALA
publisher manifest can be accessed for this purpose without a running VM or
private goal-state URL, and whether region/channel changes affect it.
