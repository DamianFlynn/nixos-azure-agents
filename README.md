# Azure agents for NixOS — unofficial community project

> **Community-maintained by [Damian Flynn](https://github.com/DamianFlynn).
> Not supported or endorsed by Microsoft. NixOS is not a vendor-supported platform
> for these agents. Local Defender real-time interception and eBPF worked in native-host
> mode in one isolated test on 2026-12-03, including after reboot; cloud EDR reporting
> and Azure correlation are not validated. Experimental, not a protection assurance.**

Independent Nix packages and opt-in NixOS modules for Azure Monitor Agent and an
experimental Defender for Endpoint sensor. Recipes fetch vendor software at build
time, preserve its native bytes, and supply independent runtime integration;
this repository distributes no vendor binaries and offers no binary cache.

![Line illustration of servers connected through an open package to an abstract cloud](docs/assets/hero.png)
*Independent packaging and runtime connections — not certification or endorsement.*

## Status: read before enabling

| Agent | Evidence and limits (last completed Azure test: 2026-12-03) |
|---|---|
| **Monitor** — AMA 1.46.1 / DEB 1.46.1-1628 | **Passed the narrow module lifecycle:** truthful NixOS Heartbeat, CPU/memory/root-disk percentage and journal ingestion, full module reboot, live DCR change, public 1.46.0-1610 ↔ 1.46.1-1628 cycle, removal and missing-identity/association failures. One isolated NixOS 26.05 / kernel 6.18.63 x86_64 Azure test, not all collectors, kernels or safe fleet upgrades. |
| **Defender** — MDE 101.26101.0000 | **Experimental native-host mode:** two different host EICAR downloads were automatically quarantined, the second after reboot; licensed/healthy with vendor-selected unchanged eBPF object. **Cloud EDR freshness and Azure-resource correlation are not validated.** FHS mode missed host interception and is diagnostics only; local success is not a claim that the host is protected. |

Both agents default **off**. See [actual source releases](https://github.com/DamianFlynn/nixos-azure-agents/releases),
[the version policy](docs/08-maintenance.md) and [status and limitations](docs/06-operations.md).
A prepared release entry or a successful dry run is not a published tag.

## What this is, and what it is not

- **Is:** Nix recipes that fetch Microsoft's agent archives at build time, check pinned
  hashes, keep the native bytes unchanged, and an opt-in NixOS module that runs them
  under independent systemd units with a truthful (NixOS) OS identity.
- **Is not:** a Microsoft product, a supported configuration, a bypass of vendor checks, or
  a protection claim. The official AMA installer refuses NixOS (exit 51); this project does
  not run, patch or imitate it.
- **No vendor binaries** are committed, released or cached here. You build on your own
  machine and are responsible for your Microsoft entitlement. Both packages are `unfree`;
  [licensing](docs/licensing.md) explains why public fetchability is not a redistribution
  grant and why you should not publish images or caches containing the agents.
- **Defender:** native-host mode is the recommended experimental path, with an explicit
  host-wide loader/PAM layout. Local interception and eBPF passed in one isolated test,
  including after reboot; sustained cloud EDR and Azure correlation did not. Read the
  [security/compatibility implications](docs/adrs/0006-defender-native-host.md) before enabling.
- **Monitor:** the tested percentage-gauge/journal lifecycle passed; its physical-root
  disk gauge requires unchanged Telegraf in the host mount namespace through an external
  loader, not a synthetic FHS root metric or a general arbitrary-counter implementation.

## Use it in your flake

Add the input (`nixpkgs` is the NixOS 26.05 channel in this flake; follow your own):

```nix
inputs.azure-agents = {
  url = "github:DamianFlynn/nixos-azure-agents";
  inputs.nixpkgs.follows = "nixpkgs";
};
```

Bind the outputs argument as `outputs = inputs@{ self, nixpkgs, ... }: ...;`
so `inputs.azure-agents` is in scope, then import the module in one host.
`nixosModules.default` is the module; `nixosModules.monitor` and
`nixosModules.defender` are aliases of the same combined module, not separate switches.

```nix
modules = [
  inputs.azure-agents.nixosModules.default
  ({ ... }: {
    nixpkgs.config.allowUnfree = true; # review vendor terms and your entitlement
    services.azureAgents.monitor = {
      enable = true;
      acknowledgeUnsupported = true;   # required; module assertion fails without it
      managedIdentityClientIdFile = "/run/azure-agents/identity-client-id";
    };
  })
];
```

Options under `services.azureAgents` (read from `modules/agents.nix`; full table in
[reference](docs/05-reference.md)). Everything is **off by default**; importing the module
alone changes nothing.

| Option | Default | Notes |
|---|---|---|
| `monitor.enable` / `defender.enable` | `false` | Starts the units |
| `monitor.acknowledgeUnsupported` / `defender.acknowledgeUnsupported` | `false` | Must be `true` when enabled |
| `monitor.package` / `defender.package` | the flake's package | Nullable; must be non-null when enabled |
| `monitor.managedIdentityClientId` | `""` | Public UUID of the identity assigned to the VM, never a token |
| `monitor.managedIdentityClientIdFile` | `null` | Absolute runtime path outside `/nix/store`; file holds only the assigned UAMI UUID. Null plus empty selector uses real system-assigned identity |
| `monitor.installRuntimeSupport` | `false` | Install units without boot activation; still requires unsupported acknowledgement |
| `monitor.sources` | `[ "cpu" "memory" "disk" "journal" ]` | Local subset of actual DCR; only documented percentage gauges |
| `monitor.journalFacilities` | `[ "user" "daemon" ]` | Native DCR filtering still applies |
| `monitor.configTimeoutSec` | `180` | Bounded cache wait, failure exits 78 without retry storm |
| `defender.runtime` | `"native-host"` | Recommended experimental mode with host-wide ABI footprint; `"fhs-diagnostic"` cannot provide host real-time protection |
| `monitor.environmentFile` | `/etc/opt/microsoft/azuremonitoragent/default` | Only this value is accepted today |
| `defender.onboardingFile` | `null` | Absolute runtime string path outside the store, root-only JSON you supply |

The flake also exposes `packages.x86_64-linux.{azure-monitor-agent,azure-monitor-agent-previous,ama-payload,mdatp,mdatp-native,mdatp-fhs-diagnostic,mdatp-payload}`
and `overlays.default`. Only `x86_64-linux` is defined.

## Try it without Azure

These need no Azure account and do not enrol anything (run from a clone). Python checks and
`nix flake show` were verified on macOS arm64 for this README; the Nix build and VM checks need
x86_64-linux (KVM for the VM test). Those builds/checks run on GitHub-hosted Linux,
not on the Mac; [Actions](https://github.com/DamianFlynn/nixos-azure-agents/actions)
records the exact revisions and results.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 tests/test_collectors.py runtime/generate-collectors.py
python3 -m unittest discover -s tests -p test_discovery.py
python3 -m unittest discover -s tests -p test_source_tree.py
python3 tools/check-source-tree.py
python3 tools/check-doc-links.py
nix flake check --no-build                  # evaluate only
nix build .#azure-monitor-agent .#mdatp --no-link -L   # downloads vendor archives
nix flake check -L                          # evaluation, byte/library/generator checks and three offline VM suites
```

Package builds download Microsoft's archives from the public publisher URLs. A passing check
proves packaging and generated configuration only, not ingestion and not protection.

## What you must supply

A real Azure environment, none of which this flake creates:

- an Azure VM (Monitor reads real instance metadata) with an enabled system-assigned
  identity, or an assigned UAMI selected by its public client UUID;
- a **Log Analytics workspace**, a Linux **data collection rule** (and a DCE if your network
  design needs one) and a **DCR association** to that VM;
- outbound HTTPS and metadata access (plus DNS/routing for private networking);
- for Defender: a valid **Defender for Endpoint / server entitlement**, your own onboarding
  JSON, and consent to the telemetry. Onboarding material never goes in the Nix store or git.

Details and permission guidance: [consumer guide](docs/04-how-to-use.md).

## What the flake deliberately does not do

It does not create workspaces, DCRs, associations or identities; read VM tags; publish
binaries, images or a cache; accept tokens, workspace keys or onboarding data as Nix values;
patch or disable vendor integrity, tamper or platform checks; auto-restart a unit through a
vendor refusal; or promise support, upgrades or protection. Discovery hashes are computed by
this project, not publisher-authenticated, and a weekly workflow only opens a PR for human review.

## Try it and tell me where it breaks

This is early. Follow [Try it](docs/try-it.md), then open an issue: a
"it worked for me" report is as useful as a bug.

## Architecture at a glance

```mermaid
flowchart LR
  Vendor[Microsoft HTTPS distribution] -->|pinned fetch| Recipe[Nix recipes]
  Recipe -->|unchanged native bytes| Runtime[FHS AMA core and host collectors / native Defender]
  Module[Default-off NixOS module] -->|explicit opt-in| Runtime
  Runtime -->|real identity and configuration; cloud coverage separately validated| Azure[Azure services]
```

The official AMA installer refuses NixOS; this project **does not run or patch
that installer**. It uses an independent launcher with truthful OS identity.
Native licence, integrity, activation, tamper and platform checks remain intact.
Discovery hashes are **computed by this project, not publisher-authenticated**.
Read [how it works](docs/02-concepts.md) and [licensing](docs/licensing.md).

## Documentation

[Documentation index](docs/00-index.md) · [Getting started](docs/01-getting-started.md)
· [Concepts](docs/02-concepts.md) · [Architecture](docs/03-architecture.md)
· [Consumer how-to](docs/04-how-to-use.md) · [Reference](docs/05-reference.md)
· [Try it](docs/try-it.md) · [Operations](docs/06-operations.md) · [Contributing](CONTRIBUTING.md)
· [Security](SECURITY.md) · [Decisions](docs/adrs/00-index.md)
· [Changelog](CHANGELOG.md) · [Questions for Microsoft](docs/09-microsoft-questions.md)

[MIT](LICENSE) covers this project's original code; vendor software remains under
its own terms. Users are responsible for entitlement and compliance. No support
SLA or reliable Defender protection is promised; use a vendor-supported platform
when contractual support or certified endpoint protection is required.
