# Unofficial Azure agents for NixOS

**Independent community experiment. Not Microsoft-supported, endorsed or affiliated.
NixOS is not a supported distribution for these agents. Do not rely on this
Defender package for host protection.** Maintained in a personal capacity; Microsoft
MVP status does not confer product endorsement or a support contract.

| Agent | Status and evidence (last isolated test: 2026-12-03) |
|---|---|
| Azure Monitor Agent 1.46.1 / DEB 1.46.1-1628 | Works for NixOS-identifying Heartbeat, real CPU Perf and user/daemon Syslog ingestion in an isolated Azure test. Narrow collector profile, not full AMA parity. Full declarative cold boot, live DCR changes and update/rollback matrix not yet proven. |
| Defender for Endpoint 101.26101.0000 | **Experimental.** Onboards/licenses, loads engine, updates definitions and detects EICAR by on-demand scan. Host real-time interception failed twice despite healthy/enabled reports; eBPF did not initialise. No reliable protection or Azure-resource correlation claim. |

## What this does (and does not do)

Fetches Microsoft's packages by pinned version/hash, preserves native bytes and
notices, and supplies FHS launchers plus independent NixOS units/configuration.
**We do not run the AMA extension installer.** Its official wrapper rejects NixOS
with code 51. These are separately implemented independent launchers, not a port
that tricks that installer into succeeding. Actual `/etc/os-release` and kernel
identity remain NixOS. Native licence, integrity, activation, tamper and platform
checks stay intact; stop on a refusal, never patch it out.

No vendor executables are in Git. No binary cache or release assets are offered.
Payloads are **unfree**; fetch recipes do not grant rights to redistribute binaries
or agent-bearing images. See [licensing](docs/licensing.md), the
[implementation plan](docs/plan.md), and [contributing](CONTRIBUTING.md).

## Flake interface (x86_64-linux only)

Packages: `azure-monitor-agent`, `ama-payload`, `mdatp`, `mdatp-payload`.
Modules: `monitor`, `defender`, `default` (aliases of one shared option definition;
import just one). Overlay: `overlays.default`. Checks include byte manifests,
module evaluation, collector tests and a no-Azure NixOS VM with a mock sensor.
Allow unfree explicitly in the consuming system and have applicable entitlements.

```nix
# Add this repo as a pinned flake input and make its nixpkgs follow yours.
imports = [ inputs.azure-agents.nixosModules.default ];
nixpkgs.config.allowUnfree = true;
services.azureAgents.monitor = {
  enable = true;
  acknowledgeUnsupported = true;
  # The real public client UUID of an identity assigned to this VM:
  managedIdentityClientIdFile = "/run/azure-agents/identity-client-id";
};
```

Both agents default **off**. A host/operator creates the public identity file at
runtime, associates a real Linux DCR and supplies outbound connectivity. No
workspace shared key is used. Current collector supports `% Processor Time`
only, and forwards user/daemon journal entries to the actual DCR-cache listener;
unsupported counter mappings fail rather than manufacture telemetry. IMDS-derived
resource tags describe the real VM. Retained service names contain `-spike` to
make their experimental heritage explicit; these are not stable unit APIs.

Defender needs separate server entitlement, tenant onboarding and privileged
telemetry consent. Optional `services.azureAgents.defender.onboardingFile` is a
**string absolute runtime path**, outside `/nix/store`, to root-only onboarding
JSON supplied by an operator/secret manager. Never use a Nix path, inline JSON,
flake argument, tag value or `environment.etc.*.text` for secrets. The module
copies it to the vendor path with 0600 permissions before startup. It does not
fetch or execute onboarding scripts, enable a paid cloud plan, or offboard you.

## Validation and support

On Linux: `nix flake check -L` and
`nix build .#azure-monitor-agent .#mdatp --no-link -L`. CI uses hosted Linux/KVM,
no Azure credentials and no real onboarding. Mock VM success is **not** sensor
coverage or cloud-ingestion evidence. The inherited Azure evidence was a bounded
runtime test, not a declaration that these newly packaged modules have passed
cold-boot or long-term production tests.

No SLA, security certification or incident-response service. Use a vendor-supported
OS when supported monitoring or certified endpoint protection is mandatory.
Report reproducible packaging bugs as issues with synthetic/redacted evidence;
never upload onboarding files, tokens, resource identities or vendor payloads.
For security-sensitive reports use GitHub's private vulnerability reporting if
enabled; otherwise contact the repository owner privately before filing details.
Do not treat this experimental repository as the vendor's security-report channel.

Weekly [anonymous publisher-manifest discovery](docs/acquisition-and-updates.md)
compares three manifests and streams the newest explicitly listed AMA archive
from two listed mirrors, opening a human-review PR on changed findings. Archive
hashes are **computed by us at discovery time, not publisher-authenticated**
(trust on first use); the manifests contain no archive hash/signature. Unlisted
versions are never fetched/selected, even if a cached archive is public. Updates
still require human provenance/licence review, inventory comparison and licensed
Azure/runtime tests; MDE versions expire. A discovery PR is a review prompt, not
an automatic binary update. No release is tagged yet. See the
plan for honest maintenance estimates, two-update-cycle release gate, integration
design and open Microsoft questions. Publication is the owner's decision.
