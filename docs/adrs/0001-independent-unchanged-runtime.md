# 0001 — Independent runtime with unchanged native bytes

- Status: Refined by [0005](0005-monitor-host-disk-collector.md) for host disk collection and partly superseded by [0006](0006-defender-native-host.md) for native Defender; byte/no-bypass rules remain.
- Date: 2026-12-03
- Decision owner: Damian Flynn

## Context and options

The official AMA extension rejects NixOS with exit 51. Patching the installer,
spoofing a supported distribution, patching ELF paths or forcing tamper checks
would obscure unsupported behaviour and jeopardise integrity. A supported OS is
the correct alternative when vendor support is required.

## Decision

Provide source-only Nix recipes, unchanged native payloads and an independent
FHS/systemd runtime integration using truthful NixOS identity. Do not execute or
patch the extension installer, distribution maintainer scripts or vendor
licence/platform/integrity/tamper checks. Preserve vendor notices and keep its
licences separate from this project's MIT code.

## Consequences and verification

Consumers acquire vendor software at build time and must assess entitlement.
No vendor binary cache or distribution-rights promise is offered. Native-byte
checks enforce integrity, but cannot prove compatibility or vendor support.
See [licensing](../licensing.md) and [architecture](../03-architecture.md).
