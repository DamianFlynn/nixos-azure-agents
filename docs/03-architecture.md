# 03 — Architecture (arc42-style)

## 1. Goals and stakeholders

Let NixOS users evaluate two unchanged vendor payloads through explicit,
independent packaging. Priorities are truthful status, native integrity,
reproducible source configuration and default-off operation. Consumers need
clear opt-in boundaries; maintainers need reviewable provenance and tests; the
vendor retains ownership of its support and licensing decisions.

## 2. Constraints

Only x86_64-linux is exposed. Vendor software is unfree and separately licensed.
NixOS is not vendor-supported. No vendor binary redistribution, Azure resource
provisioning or claim of reliable Defender real-time protection is in scope.

## 3. Context and boundaries

```mermaid
flowchart LR
  Maintainer[Maintainer] -->|review pins and terms| Git[Public source repository]
  Git -->|flake input locked by consumer| Build[Consumer Nix build]
  Vendor[Vendor HTTPS endpoints] -->|fixed-output downloads| Build
  Build -->|unchanged native outputs| VM[Consumer NixOS VM]
  Operator[Consumer operator] -->|runtime identity and onboarding files| VM
  Operator -->|resources and DCR association| Azure[Azure control plane]
  VM -->|identity and configuration then telemetry| Azure
```

The source repository and Azure tenant are separate trust domains. This project
has no service identity or access to a consumer's telemetry, subscription or
onboarding data.

## 4. Solution strategy

Nix recipes pin upstream bytes; FHS environments supply AMA core/launcher libraries,
while host Telegraf uses an external loader and recommended experimental Defender
runs natively with explicit host-wide ABI aliases. No native program is patched.
NixOS modules define users, paths and
service relationships. Independent launch/generation scripts translate runtime
configuration while preserving actual NixOS identity. All activation requires
both enablement and unsupported-platform acknowledgement.

## 5. Building blocks

| Component | Responsibility |
|---|---|
| `pkgs/` | Unchanged payloads, explicit stable/previous AMA pins, AMA FHS/host launchers and native/diagnostic Defender |
| `modules/agents.nix` | Options, default-off assertions, users, state and systemd |
| `modules/mdatp-native-host.nix` | Explicit conventional interpreter, read-only host bind and actual-host PAM alias |
| `runtime/mdatp-native-layout.sh` | Manifest/namespace/owned-path guards and conservative cleanup |
| `runtime/ama-prerequisites.py` | Real IMDS identity preflight, no response/token logging |
| `runtime/bootstrap-ama.sh` | Monitor setup using runtime managed identity |
| `runtime/generate-collectors.py` | Real DCR collectors translated to local config |
| `tools/discover-upstream.py` | Anonymous, allowlisted public-version observation |
| `tests/`, `flake.nix` | Unit, evaluation, byte-integrity and VM checks |

## 6. Runtime view

```mermaid
sequenceDiagram
  participant S as systemd
  participant L as Independent preparation script
  participant A as Unchanged AMA processes
  participant I as Azure instance metadata
  participant C as Azure services
  participant G as Independent collector generator
  S->>L: validate opt-in identity and native bytes
  L->>L: prepare paths and environment
  S->>A: start core and launcher in FHS
  A->>I: real VM identity / temporary credentials
  A->>C: retrieve associated configuration
  C-->>A: DCR data cached locally
  S->>G: bounded cache wait; generate selected percentage gauges/journal
  G->>I: read actual VM metadata
  G->>G: write local collector configuration
  S->>A: host Telegraf via external loader; journal forwarding
  A->>C: telemetry (tested profile only)
```

Defender's native preparation binds original bytes read-only into host mounts and
aliases the actual host PAM inode, with real libelf dependency and conventional
interpreter. Local eBPF/interception passed in one isolated test including after
reboot; FHS remains diagnostics only. A running process or local success does not
establish cloud EDR freshness, Azure correlation or that the host is protected.

## 7. Deployment view

One consumer-owned NixOS VM hosts the modules. Writable vendor state lives under
`/var`; runtime inputs live outside the store; native payloads and wrappers are
in immutable outputs. Azure identities, DCRs, DCEs when required, workspace and
associations are consumer-owned prerequisites, not resources deployed here.

## 8. Cross-cutting concepts

Least privilege: deployers and guest identities have different permissions.
Privacy: diagnostics must exclude tokens, identity/tenant/host identifiers and
telemetry. Integrity: compare original native bytes, never repair tamper failures
by editing them. Reproducibility: consumers commit their lock file; discovery
observations never silently move production pins.

## 9. Architecture decisions

[ADR index](adrs/00-index.md): independent launcher, byte preservation, explicit
unsupported opt-in, human-reviewed discovery/pin proposals, upstream-versioned
source releases, and evidence boundaries.

## 10. Quality requirements and evidence

| Quality | Verification |
|---|---|
| No native modifications | Native-byte checks for AMA and Defender |
| No surprise activation | Module evaluation plus assertions and default-off VM |
| Correct collector translation | Synthetic DCR unit tests; do not infer all DCR support |
| Reproducible observation | Manifest disagreement and dual-mirror hash tests |
| Public-safe source | Artifact gate and full reachable-history secret scan |
| Runtime fitness | One isolated AMA lifecycle/local native-MDE test; cloud EDR/correlation and broader matrix incomplete |

## 11. Risks and technical debt

NixOS compatibility can change at any vendor release. FHS/kernel assumptions,
eBPF initialisation, tamper controls, licensing interpretation and absent public
publisher-authenticated AMA hashes remain risks. Host-wide loader/PAM ownership,
startup warnings, incomplete unit resource accounting, mutable-state rollback and
unvalidated cloud EDR/correlation require separate review. The isolated lifecycle
pass is not a broad supported matrix. Neither passing CI nor unchanged bytes
remove these risks; see [operations](06-operations.md).

## 12. Glossary

**AMA:** Azure Monitor Agent. **MDE:** Microsoft Defender for Endpoint.
**DCR:** Data Collection Rule. **DCE:** Data Collection Endpoint.
**FHS:** Filesystem Hierarchy Standard compatibility environment.
**UAMI:** user-assigned managed identity. **TOFU:** trust on first use.
