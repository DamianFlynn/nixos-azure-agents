# Implementation plan — unofficial Azure agents on NixOS

Status: initial implementation plan, recorded before implementation. This is an
independent community experiment, NOT a Microsoft product, endorsement or support
commitment. NixOS is not a vendor-supported platform for these agents.

## Scope and non-goals

Provide original fetch recipes and opt-in NixOS modules for unmodified Azure
Monitor Agent (AMA) and experimental Defender for Endpoint (MDE), x86_64-linux
only. No installer/platform-check patching, false OS identity, licence bypass,
vendor binaries in Git, binary cache, Azure deployment or released image. No
promise of complete AMA feature coverage or working Defender host protection.
Other architectures need independently acquired hashes and runtime evidence.

## Baseline and second import

Initial source was reviewed in a separate isolated image-building experiment.
Its private history is not a public dependency or an accessible evidence link.
Import only packaging, module and
independent runtime helpers; never copy private reports, estate fixtures or
control-plane scripts. Remove the private host-name assertion from the collector.
Round 2 is concurrent: perform a second, separately reviewed import of module
hardening and publishing recommendations once its worker reports; no sensor
namespace redesign is assumed successful. Record any differences explicitly.

## Layout and outputs

- `pkgs/{azure-monitor-agent,mdatp}.nix`: vendor fetch/unpack/FHS recipes.
- `modules/agents.nix`: shared definitions, separate monitor/defender exports.
- `runtime/`: independent bootstrap and narrow DCR-to-collector generation.
- `tests/`: Python pure configuration tests and no-Azure NixOS VM tests.
- `docs/`: plan, status/licensing/maintenance/Microsoft questions.
- `.github/workflows/`: SHA-pinned CI and upstream discovery PR job.

Flake exports `packages.x86_64-linux.{azure-monitor-agent,ama-payload,mdatp,
mdatp-payload}`, `nixosModules.{monitor,defender,default}`, `overlays.default`,
and evaluation, byte-integrity, pure configuration and no-Azure VM `checks`.
Lock nixpkgs; image consumers make our nixpkgs follow their existing pin.
No external binary cache is configured. Unfree builds require explicit acceptance.

## Acquisition and licensing

AMA 1.46.1 / internal DEB 1.46.1-1628 comes from the actual Azure publisher
manifest's credential-free version-specific HTTPS URI, archive SHA256 and nested
DEB SHA256, not a guessed apt URL. MDE 101.26101.0000 comes from Microsoft's
Ubuntu production package repository, pinned SHA256. Unpack without running
maintainer scripts; `dontFixup` prevents stripping/ELF rewriting. Preserve vendor
notices and validate original byte manifests. Hashes prove pin consistency, not
publisher signatures; signature-chain verification remains a maintenance gate.
No blob retention guarantee. Never infer a new AMA URL by version substitution.

Own original code: MIT. Open extension wrapper is separately Apache-2.0; include
its licence and attribution and changed-file notice for any derived material,
conservatively including independently reconstructed environment/config mappings.
Vendor native payloads remain unfree under applicable Microsoft terms, NOT MIT or
Apache. Public downloads and allowUnfree are not redistribution grants. No vendor
archive, closure, cache or agent-bearing image may be published on this evidence.
Owner must confirm download/CI/use rights and image-distribution rights separately.

## Options, configuration and secrets

`services.azureAgents.monitor` and `.defender` default disabled and require
`acknowledgeUnsupported = true`. Packages default to this flake's recipes and are
overridable. Monitor selects the actual attached UAMI client ID, not a token or
workspace key. Runtime identity configuration may come from an absolute non-store
file; a host can stage public configuration from IMDS tags without rebuilding.
No generic shell-env injection from tags. Defender option documentation must state
that host real-time protection failed and eBPF did not initialise in last testing.
Onboarding accepts only an absolute runtime string path outside /nix/store, copies
root-only material at startup, and never accepts a Nix path or inline document.
A secret manager/operator supplies it to /run via authenticated runtime retrieval;
no secret in flake arguments, tags, logs, examples, Nix evaluation or derivations.
Treat signed onboarding material as secret even if it is not an access token.

## Testing and honest status

| Agent | Evidence inherited from isolated test, 2026-12-03 | Not established |
|---|---|---|
| AMA | Works for truthful NixOS Heartbeat, real CPU Perf and user/daemon Syslog with independent launcher; upstream native bytes unchanged | Cold boot/module activation, live DCR changes, all collectors, update/rollback, vendor support |
| MDE | Onboards/licenses, engine/definitions update, portal API first sync, on-demand EICAR detection | Host real-time interception failed twice; eBPF did not initialise; no reliable host protection or Azure-resource correlation |

Hosted CI: flake check, package/byte builds, module evaluation both disabled and
enabled with synthetic identities, pure collector validation, no-Azure VM boot
proving default-off behaviour and runtime secret copying using mock executables.
No onboarding, licensing, sensor coverage or Azure-ingestion assertion in CI.
Use GitHub-hosted Linux KVM runners; no Nix installation on the development Mac.
Never upload vendor outputs as artifacts or populate a binary cache. Real Azure
tests need separate owner approval, entitlement, budget and private evidence.

## Versions, updates and maintenance

No release tag initially. Packaging version tracks the upstream tuple in release
notes; module API changes use semantic versioning once a first release is approved.
Every version records upstream versions/hashes, nixpkgs and evidence matrix.
Weekly discovery opens an update-review PR for vendor repository changes or the
newest explicitly listed AMA version from three seeded anonymous publisher
manifests. Verify all manifest mirrors agree; use only listed archive URIs, stream
the newest version from at least two listed mirrors and require equal computed
SHA256s. These hashes are computed by us at discovery time, not publisher-
authenticated (trust on first use); the manifest supplies no hash/signature.
Record manifest/archive URIs and discovery time in the review PR, never archives.
Never guess hosts or fetch/select unlisted versions, even if a cached archive is
publicly readable. Human reviews provenance, licences, expiry and full file/hook/
dependency differences, then repins and tests cold/reboot/DCR/update/rollback and
effective Defender coverage before merging a version bump. See
[primary route and manual fallback](acquisition-and-updates.md). MDE builds expire; a stale green
CI build is not ongoing security coverage. Require two repeatable upstream update
cycles before advertising a maintained offering.

Budget, not SLA: several engineer-days to weeks initially, roughly 1–3 days/month
for AMA and 2–5 for MDE, plus upstream breakage and licensed Azure testing. An
unattended version bot cannot take responsibility for these runtime contracts.
Contributing guide must require provenance, minimal synthetic tests, no private
identifiers/secrets, no binary uploads, transparent limitations and review.

## Image integration and access

Use a separate draft image-consumer branch; do not merge it as part of this
source-only packaging work. Preserve that consumer's existing baseline.
Add pinned flake input following the image nixpkgs, import modules default-off.
Design tag bootstrap with `dn-ama-enable`, `dn-ama-acknowledge-unsupported`,
`dn-ama-identity-client-id`; every boot reads IMDS, validates exact booleans/UUID,
writes runtime public config and starts/stops a prebuilt target. Missing/invalid
settings fail closed. No Defender tag auto-onboarding. Consumer supplies a Log
Analytics workspace, Linux DCR (currently narrow CPU/user+daemon Syslog), VM DCR
association, DCE/association when required, assigned UAMI and outbound endpoints.
Deployer creates associations; guest needs no broad Contributor/Reader role or
workspace key for associated AMA ingestion. Do not invent a Logs Ingestion API
role requirement; custom ingestion/metrics have different permissions.

While private, recommend a repository-scoped read-only deploy key with private half
only in image-factory Actions secret; ephemeral SSH agent and known-host validation
for Nix git input fetching. No PAT. Remove key, secret and SSH setup and switch to
credential-free public URL when owner publishes. Never merge integration or publish
an image in this task.

## Open Microsoft/owner questions

Which exact terms govern independent recipes, hosted builds, internal use and
cross-customer images? Please document the observed public publisher manifests as
a durable contract, their rollout/withdrawal semantics and release announcements,
and provide publisher-authenticated hashes/signatures (currently absent). Is the
independent bootstrap/DCR API supported, and what is required for a NixOS support
entry? What native host-mount/kernel loader is supported for MDE, why did declared
fanotify miss writes, why did eBPF fail, and how should Azure correlation work?
Which notices, update/expiry commitments and trademark wording are required?
Owner must approve licence choice, legal position, candid unsupported status,
maintainer/security-report route and publication timing. MVP status is not a
Microsoft endorsement. Public visibility and any release remain owner decisions.
