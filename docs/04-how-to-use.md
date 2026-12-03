# 04 — Consumer how-to

## Pin a source release or commit

When an authorised release exists, its per-agent tag preserves the exact native
upstream version plus this project's packaging revision, for example
`azure-monitor-agent-1.46.1-1628-r1` or `mdatp-101.26101.0000-r1`. These examples
are a naming policy, not an assertion that those tags have been published.
AMA notes also show extension version 1.46.1 separately. Every tag names the
**whole flake**, including the other agent at the versions shown in its manifest.

```nix
# Use an actually published tag, or replace it with a reviewed full commit SHA.
inputs.azure-agents.url = "github:DamianFlynn/nixos-azure-agents/azure-monitor-agent-1.46.1-1628-r1";
inputs.azure-agents.inputs.nixpkgs.follows = "nixpkgs";
```

Find actual tags and source notes on the
[Releases page](https://github.com/DamianFlynn/nixos-azure-agents/releases), compare
[the changelog](../CHANGELOG.md), and use GitHub's **Watch → Custom → Releases**
notifications. Verify the resolved tag/commit in your committed lock file. Tags
are immutable policy points; a full commit pin is also exact and is the current
choice while no release exists. A moving main URL still locks to a commit but
requires deliberate review when updating the lock.

Release notes include every upstream version/package identifier, project-computed
archive hash, baseline and evidence level/date. Read those levels: green packaging,
VM and anonymous evaluation checks do not prove cloud lifecycle or protection;
old runtime evidence is not silently inherited by a new upstream version. Local
Defender interception/eBPF passed in one isolated native-host test including after
reboot; cloud EDR freshness and Azure correlation are not validated. Following your own nixpkgs means
your baseline can differ from the release's recorded one; retest it.

## Prepare Azure resources (outside this flake)

You need a consumer-owned Log Analytics workspace, a Linux DCR selecting the
intended data sources/destination, and a DCR association to the **actual VM**.
Provide a DCE where your network/DCR design requires one. Assign the selected
UAMI to that VM, or enable its system-assigned identity and leave both selectors empty/null. Allow outbound HTTPS and access to Azure instance metadata;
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
Null file plus empty selector uses a genuinely enabled system identity. The module
does not provision the file/identity or grant roles. `monitor.sources` selects a
local subset of CPU/memory/root-disk percentage/journal; `journalFacilities` is
separate and does not override native DCR filtering. Unsupported mappings refuse.

Check the evaluated configuration, deploy to a disposable Azure VM, and observe
all units and actual destination data. Retain the prior system generation.
A successful rebuild or active service is not ingestion proof. One isolated module
reboot, live DCR change, public version cycle and removal/negative-case matrix
passed on 2026-12-03, not every baseline or unattended-safe deployment. Physical
root disk uses unchanged Telegraf through an external host loader; review
[its namespace implications](adrs/0005-monitor-host-disk-collector.md).

## Preinstalled, runtime-disabled image integration

`monitor.installRuntimeSupport = true` installs units with boot activation
removed when `enable` is false; `acknowledgeUnsupported=true` is still required.
It still embeds unfree software; image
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

## Defender native-host experiments only

`defender.runtime="native-host"` is the recommended experimental default, with
`packages.mdatp` / `.mdatp-native`. Review the host-wide conventional interpreter,
read-only vendor bind and actual-host PAM alias in [ADR 0006](adrs/0006-defender-native-host.md).
Normal libelf resolution and real host PAM discovery were the concrete eBPF
prerequisites; no fake kernel flags or security weakening was used. A conflicting
loader or foreign path is not overwritten. `runtime="fhs-diagnostic"` selects the
separate diagnostic package and cannot provide host real-time protection.

Only enable `services.azureAgents.defender` with explicit unsupported consent
and your own valid entitlement. Provision `onboardingFile` as a root-only runtime
JSON file outside the store, or manage onboarding separately. This module copies
it to the vendor runtime path at service start. Never inline onboarding data,
commit it, or use a Nix path value that gets copied into the store.

Validate onboarding, licensing, definitions, scans and real-time interception
**separately**, then validate sustained cloud EDR/Azure correlation separately again.
The first four do not prove interception. In one isolated native-host test on
2026-12-03 two distinct host EICAR downloads were quarantined automatically, the
second after reboot, with healthy/licensed eBPF; cloud lastSeen/hunting/correlation
did not establish an end-to-end pass. Local success does not mean protected.
Use a supported host when protection or vendor support is required; never defeat
native tamper/platform/licence checks or repeat malware until it appears to pass.
Normal stop removes only owned layout aliases; abnormal shutdown/rollback can
retain paths/receipts and mutable state that need ownership inspection.
