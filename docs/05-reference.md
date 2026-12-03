# 05 — Reference

The source of truth is [`flake.nix`](../flake.nix),
[`modules/agents.nix`](../modules/agents.nix) and
[`modules/mdatp-native-host.nix`](../modules/mdatp-native-host.nix).
This interface is experimental; outputs are under `x86_64-linux` only.

## Flake outputs

| Output | Meaning |
|---|---|
| `packages.azure-monitor-agent` | AMA FHS core/launcher plus host Telegraf; `payload`, `version`, `source` passthru |
| `packages.azure-monitor-agent-previous` | Explicit public 1.46.0-1610 cycle/rollback fixture, not a moving previous-release channel |
| `packages.ama-payload` | Unchanged native payload assembly |
| `packages.mdatp`, `packages.mdatp-native` | Recommended experimental native-host launchers; requires module's host-wide ABI layout |
| `packages.mdatp-fhs-diagnostic` | FHS diagnostics only; cannot provide host real-time protection |
| `packages.mdatp-payload` | Extracted unchanged Defender payload |
| `nixosModules.default` | Both option namespaces, default off |
| `nixosModules.monitor`, `nixosModules.defender` | Aliases of the combined module, not independent activation |
| `overlays.default` | Adds AMA, native `mdatp` and diagnostic `mdatp-fhs-diagnostic` |
| `checks` | evaluation, current/previous AMA bytes, MDE bytes/native libraries, collector, discovery and three offline VM suites |

## Options: `services.azureAgents`

Both agents expose `enable=false`, `acknowledgeUnsupported=false` and nullable
`package` (corresponding package by default). A package and acknowledgement are
required when activated; Monitor preinstallation also requires acknowledgement.

| Monitor option | Default / restriction |
|---|---|
| `installRuntimeSupport` | false; install without boot activation if `enable=false` |
| `managedIdentityClientId` | empty; uses enabled system identity, or set actual assigned UAMI UUID |
| `managedIdentityClientIdFile` | null; otherwise absolute runtime string pathname outside store, holding only that UAMI UUID |
| `sources` | `[ "cpu" "memory" "disk" "journal" ]`; local subset, actual DCR authoritative |
| `journalFacilities` | `[ "user" "daemon" ]`; native DCR facility/severity filters still apply |
| `configurationMode` | `"azure-association"` only; no fabricated config endpoints |
| `configTimeoutSec` | 180; integer 10–600, bounded cache wait with exit 78 |
| `environmentFile` | `/etc/opt/microsoft/azuremonitoragent/default`; only accepted location |

Only CPU percentage, available/used memory percentage, physical-root used-disk
percentage and journal are mapped; arbitrary byte/MiB or Windows counters are not
silently translated. Unsupported mappings and mixed plugin/DCR intervals refuse.
Identity preflight checks actual IMDS without logging its token/body. Empty
selector plus null file does not create an identity; one must actually be enabled.

| Defender option | Default / restriction |
|---|---|
| `runtime` | `"native-host"`; alternative `"fhs-diagnostic"` is not host protection |
| `package` | Native package for native mode; diagnostic package for FHS mode; native mode rejects a package without `nativeHost` passthru |
| `onboardingFile` | null; if set, absolute runtime **string** outside store, copied root-owned mode 0600 at start |

No onboarding contents belong in a derivation or Nix string. The operator owns
source-file privacy, entitlement and telemetry consent.

## Units and state

Monitor: `azuremonitor-coreagent-spike`, `azuremonitoragent-spike`,
`azuremonitor-agentlauncher-spike`, `azuremonitor-config-spike`, selected
`azuremonitor-perf-spike` / `azuremonitor-journal-spike` and timer-driven
`azuremonitor-config-refresh-spike`. The legacy `-spike` unit suffix is retained
for compatibility, not a dependency on a lab. Cache changes restart dependent
collectors only; failures are not hidden by restart loops. The base XML is copied
verbatim with an ownership/hash receipt; unknown local edits refuse overwrite.
State: `/etc/opt/microsoft/azuremonitoragent`,
`/var/opt/microsoft/azuremonitoragent`, `/run/azuremonitoragent`.

Defender: `mdatp-spike`, plus native-only `mdatp-native-layout` with host-wide
conventional interpreter, read-only `/opt/microsoft/mdatp` bind, and actual host
PAM alias `/usr/lib/x86_64-linux-gnu/libpam.so.0`. Owned PAM receipt is root-only
under `/var/lib/azure-agents-mdatp-native-layout`; the bind receipt is under `/run`.
Foreign paths, mounts, private namespaces and drift refuse. Normal stop removes
only owned paths. See [native-host ADR](adrs/0006-defender-native-host.md).
State: `/etc/opt/microsoft/mdatp`, `/var/opt/microsoft/mdatp`,
`/var/log/microsoft/mdatp`. Vendor processes move into `/mde`, so unit-only
resource accounting/limits are not complete. No forced BPF object, fabricated
kernel configuration, PAM-policy replacement or platform-check bypass is used.

Removal/disable stops units, not vendor offboarding or state erasure; mutable
state and store paths are retained. Offline rollback/abnormal power loss may leave
compatibility paths requiring ownership inspection, never blind deletion.

## Sensitive data

This flake accepts no Azure account credentials, workspace keys, tenant-wide
roles or tag provisioning. Tokens, onboarding contents, diagnostics and customer
telemetry must not become flake inputs, test fixtures or public attachments.
