# Azure agents for NixOS — unofficial community project

> **Community-maintained by [Damian Flynn](https://github.com/DamianFlynn).
> Not supported or endorsed by Microsoft. NixOS is not a vendor-supported platform
> for these agents. Defender real-time protection is not working in the last test.**

Independent Nix packages and opt-in NixOS modules for Azure Monitor Agent and an
experimental Defender for Endpoint sensor. Recipes fetch vendor software at build
time, preserve its native bytes, and supply independent runtime integration;
this repository distributes no vendor binaries and offers no binary cache.

![Line illustration of servers connected through an open package to an abstract cloud](docs/assets/hero.png)
*Independent packaging and runtime connections — not certification or endorsement.*

## Status: read before enabling

| Agent | Evidence and limits (last completed Azure test: 2026-12-03) |
|---|---|
| **Monitor** — AMA 1.46.1 / DEB 1.46.1-1628 | **Works for the tested profile:** truthful NixOS Heartbeat, real CPU Perf and user/daemon Syslog ingestion in an isolated Azure runtime test; vendor bytes unchanged. Full declarative cold boot, live DCR change, broader collectors and update/rollback are not yet covered. |
| **Defender** — MDE 101.26101.0000 | **Experimental:** onboards/licenses, updates definitions and scans on demand. **Host real-time interception failed twice; eBPF did not initialise.** A second investigation is in progress, not a protection pass. |

Both agents default **off**. No release is tagged. See [status and limitations](docs/06-operations.md).

## Quick start

On an existing **x86_64-linux NixOS** host, add to its flake:

```nix
inputs.azure-agents = {
  url = "github:DamianFlynn/nixos-azure-agents";
  inputs.nixpkgs.follows = "nixpkgs";
};
```

Bind the outputs argument as `outputs = inputs@{ self, nixpkgs, ... }: ...;`
so `inputs.azure-agents` is in scope, then add to that host's modules:

```nix
inputs.azure-agents.nixosModules.default
({ ... }: {
  nixpkgs.config.allowUnfree = true; # review vendor terms and your entitlement
  services.azureAgents.monitor = {
    enable = true;
    acknowledgeUnsupported = true;
    managedIdentityClientIdFile = "/run/azure-agents/identity-client-id";
  };
})
```

Lock the input with `nix flake lock`. Before activation, your runtime provisioning
must create that file with the real public client UUID of an identity assigned
to the VM, and you must supply the Azure resources and associations described in
the [consumer guide](docs/04-how-to-use.md). This is not a standalone copy/paste
Azure deployment. Never put tokens or onboarding material in the Nix store.

## Architecture at a glance

```mermaid
flowchart LR
  Vendor[Microsoft HTTPS distribution] -->|pinned fetch| Recipe[Nix recipes]
  Recipe -->|unchanged native bytes| FHS[FHS runtime]
  Module[Default-off NixOS module] -->|explicit opt-in| FHS
  FHS -->|real identity and DCR configuration| Azure[Azure services]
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
· [Operations](docs/06-operations.md) · [Contributing](CONTRIBUTING.md)
· [Security](SECURITY.md) · [Decisions](docs/adrs/00-index.md)
· [Changelog](CHANGELOG.md) · [Questions for Microsoft](docs/09-microsoft-questions.md)

[MIT](LICENSE) covers this project's original code; vendor software remains under
its own terms. Users are responsible for entitlement and compliance. No support
SLA or reliable Defender protection is promised; use a vendor-supported platform
when contractual support or certified endpoint protection is required.
