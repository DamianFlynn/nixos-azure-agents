# 0006 — Experimental Defender native-host mode and explicit ABI layout

- Status: Accepted
- Date: 2026-12-03
- Decision owner: Damian Flynn
- Supersedes: the FHS-only Defender strategy of [0001](0001-independent-unchanged-runtime.md), not its byte/no-bypass rules.

## Context and alternatives

FHS sensor processes missed host interception despite healthy/licensed status;
the actual AV/EDR process mount scope differed from the host. A wrapper MainPID,
on-demand scan or fanotify descriptor was not a protection pass. Keep FHS as
explicit **diagnostics only**, never host real-time protection. The supported
alternative for protection/vendor support remains a vendor-supported platform.

## Decision and two concrete eBPF prerequisites

Recommend `runtime="native-host"` for acknowledged experiments, still disabled by
default. Execute original vendor files directly in host mounts, with normal ABI
dependencies and the vendor's own BPF selection/checks. The isolated test needed:

1. Real `libelf.so.1` resolution through the normal elfutils library dependency;
   include real PAM ABI too, not a substitute library or forced BPF object.
2. The **actual host `security.pam.package` inode** at the vendor's fixed
   `/usr/lib/x86_64-linux-gnu/libpam.so.0` discovery path for uprobes. This aliases
   the real library; it does not replace PAM authentication policy or implement
   a fake/special PAM shim.

The module additionally exposes genuine booted-kernel embedded config read-only
through normal `configs` and gzip/zcat. No flags are fabricated or security
restrictions relaxed; config exposure is not claimed to be the sole/necessary fix.

## Compatibility aliases and security implications

- **Conventional glibc interpreter (`environment.ldso`):** host-wide declarative
  ELF-loader alias, not per-process FHS isolation, ELF patching or nix-ld wrapping.
  It affects other conventional ELF execution. A conflicting owner-selected loader
  is not forced away; consumers must review loader provenance and compatibility.
- **`/opt/microsoft/mdatp`:** original immutable vendor tree read-only bound into
  the host namespace. The helper verifies original manifest bytes and refuses
  private namespaces, foreign mounts/content, writable remount drift and changed
  receipts. This exposes the host to the real sensor; a read-only bind is not
  process confinement or a support/entitlement grant.
- **PAM path:** alias to the real host inode, with root-only persistent owned-link
  receipt. Foreign targets and drift fail closed, never overwritten. Normal stop
  validates all ownership before cleanup, removing only its own link/bind.
  Abnormal power loss or offline rollback can retain paths; inspect receipts and
  actual ownership before repair, never delete an unknown replacement blindly.
- **Library search path:** real vendor/system libraries, with preload/audit
  injection cleared; not a signature, platform or licence override. No BPF/LSM,
  verifier, sysctl, tamper or enterprise prevention policy is disabled or enabled.

Native `MainPID` is directly supervised, but the vendor moves processes into
`/mde`: unit-only accounting/limits are not complete sensor enforcement. Small
vendor helpers may retain separate namespaces. SDK warnings, drops and transient
unhealthy startup remain; bounded readiness is observation, not retry-until-pass.

## Evidence and remaining boundary

One isolated NixOS 26.05 / Linux 6.18.63 x86_64 Azure test on 2026-12-03 observed
two distinct host EICAR downloads automatically quarantined before a read/custom
scan, the second after reboot; licensed/healthy with unchanged vendor-selected
eBPF object and all 364 original MD5 entries intact. It does **not** mean the host
is protected. Cloud lastSeen did not advance, a bounded hunting query was empty
and the process stimulus had a fixture error; sustained cloud EDR, Azure-resource
correlation and Defender for Cloud linkage remain unvalidated.

Offline VM tests exercise only synthetic layout ownership/drift/cleanup, not a
fake Microsoft licence, telemetry or protection endpoint. Source-only CI and
local success establish no supported matrix or redistribution permission.
