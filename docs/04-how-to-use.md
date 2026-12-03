# 04 — Consumer how-to

## Prepare Azure resources (outside this flake)

You need a consumer-owned Log Analytics workspace, a Linux DCR selecting the
intended data sources/destination, and a DCR association to the **actual VM**.
Provide a DCE where your network/DCR design requires one. Assign the selected
UAMI to that VM. Allow outbound HTTPS and access to Azure instance metadata;
private networking also needs correct DNS and endpoint routing. Obtain real
resource identifiers through your own authorised deployment, never from examples.

The deployer needs scoped rights to create/use the workspace, DCR and optional
DCE, write VM associations, and assign/use the managed identity. Separate these
control-plane permissions from the guest identity. For the tested AMA pipeline,
the guest did **not** need broad Contributor/Reader, a workspace shared key or
Monitoring Metrics Publisher. Do not grant roles speculatively; follow the
current Microsoft documentation for your precise destination and scenario.

## Declarative Monitor activation

Use the README flake snippet. `monitor.enable = true` requires
`acknowledgeUnsupported = true` and a real identity input. Prefer
`managedIdentityClientIdFile`, an absolute runtime string pathname outside
`/nix/store`, whose file contains only the assigned UAMI's public client UUID.
Alternatively set `managedIdentityClientId` to the actual public UUID (not a token).
The module does not provision this file or assign the identity for you.

Check the evaluated configuration, deploy to a disposable Azure VM, and observe
all units and actual destination data. Retain the prior system generation.
A successful rebuild or an active service is not an ingestion proof. Cold-boot
lifecycle is still a validation gap, not an already-supported deployment promise.

## Preinstalled, runtime-disabled image integration

`monitor.installRuntimeSupport = true` installs units with boot activation
removed when `enable` is false. It still embeds unfree software; image
redistribution needs separate rights review. A host-specific controller must
validate runtime consent, identity, start/stop ordering and persistence.
This flake does not read VM tags or provide that controller.

One separate, **draft** image consumer uses these public configuration tags:

| Tag | Value/meaning |
|---|---|
| `dn-ama-enable` | `true` requests Monitor activation |
| `dn-ama-acknowledge-unsupported` | `true` records explicit unsupported consent |
| `dn-ama-identity-client-id` | Actual assigned UAMI public client UUID |

These tags are that consumer's contract, not universal Azure or flake options.
They contain no credentials. The consumer must reject missing/invalid consent
and identities, reconcile a changed/removed tag, and keep the baseline image's
nixpkgs unchanged. Its integration remains unmerged; the tags do not establish
production readiness of this module.

## Defender experiments only

Only enable `services.azureAgents.defender` with explicit unsupported consent
and your own valid entitlement. Provision `onboardingFile` as a root-only runtime
JSON file outside the store, or manage onboarding separately. This module copies
it to the vendor runtime path at service start. Never inline onboarding data,
commit it, or use a Nix path value that gets copied into the store.

Validate onboarding, licensing, definitions, scans and real-time interception
**separately**. The first four do not prove the fifth. Last testing failed
real-time interception and eBPF initialisation twice; use a supported host when
actual endpoint protection is required. Do not defeat vendor tamper or platform
checks to make a health result pass.
