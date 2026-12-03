# 05 — Reference

The source of truth is [`flake.nix`](../flake.nix) and
[`modules/agents.nix`](../modules/agents.nix); this is the current interface, not a
stability promise. All package/check outputs are under `x86_64-linux`.

## Flake outputs

| Output | Meaning |
|---|---|
| `packages.azure-monitor-agent` | AMA FHS wrappers with `payload` passthru |
| `packages.ama-payload` | Unchanged native payload assembly |
| `packages.mdatp` | Defender FHS wrappers with `payload` passthru |
| `packages.mdatp-payload` | Extracted unchanged Defender payload |
| `nixosModules.default` | Both option namespaces, default off |
| `nixosModules.monitor`, `nixosModules.defender` | Aliases of the same combined module, not independent activation |
| `overlays.default` | Adds `azure-monitor-agent` and `mdatp` to consumer pkgs |
| `checks` | `evaluation`, `ama-bytes`, `mdatp-bytes`, `collector`, `discovery`, `vm` |

## Options: `services.azureAgents`

Both `monitor` and `defender` expose `enable` (false),
`acknowledgeUnsupported` (false) and `package` (corresponding package by default,
nullable type; must be non-null when activated).

| Monitor option | Default / restriction |
|---|---|
| `installRuntimeSupport` | false; install without boot activation if `enable` false |
| `managedIdentityClientId` | empty; real assigned UAMI client UUID when supplied |
| `managedIdentityClientIdFile` | null; otherwise absolute runtime string pathname outside store |
| `environmentFile` | `/etc/opt/microsoft/azuremonitoragent/default`; only this location currently accepted |

`installRuntimeSupport` is a distinct image-integration mode: it can install
without `acknowledgeUnsupported`, but is not runtime consent or activation.
A real identity input is still required by the module assertion.

Defender's `onboardingFile` defaults to null. When set, it must be an absolute
runtime **string**, outside `/nix/store`; the operator must enforce privacy of the
source file. Its contents are copied root-owned mode 0600 at start.

## Units and state

Monitor units: `azuremonitor-coreagent-spike`, `azuremonitoragent-spike`,
`azuremonitor-agentlauncher-spike`, `azuremonitor-config-spike`,
`azuremonitor-perf-spike`, `azuremonitor-journal-spike` and
`azuremonitor-config-refresh-spike` (timer-driven refresh). Runtime state/config
is under `/etc/opt/microsoft/azuremonitoragent`,
`/var/opt/microsoft/azuremonitoragent` and `/run/azuremonitoragent`.
The generator currently covers a narrow CPU/journal profile, not all DCR schemas.

Defender unit: `mdatp-spike`. State/config lives under
`/etc/opt/microsoft/mdatp`, `/var/opt/microsoft/mdatp` and
`/var/log/microsoft/mdatp`. Units deliberately do not repeatedly restart through
a vendor refusal. See [operations](06-operations.md) before changing that policy.

## Configuration inputs and sensitive data

This flake accepts no Azure account credentials, workspace keys, tenant-wide
roles or tag provisioning. Runtime tokens, onboarding contents, diagnostic
bundles and customer telemetry must never become flake inputs, derivation
arguments, test fixtures or public issue attachments.
