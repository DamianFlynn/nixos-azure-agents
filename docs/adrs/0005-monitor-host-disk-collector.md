# 0005 — Monitor disk collector in the host mount namespace

- Status: Accepted
- Date: 2026-12-03
- Decision owner: Damian Flynn
- Refines: [0001](0001-independent-unchanged-runtime.md)

## Context and alternatives

FHS execution of Telegraf observed its compatibility root, not the physical host
root. A `/host` prefix still yielded a synthetic zero gauge in the isolated test.
Fabricating a corrected metric, changing vendor bytes or claiming general counter
support would be misleading. A supported OS remains the supported alternative.

## Decision

Run the **unchanged vendor Telegraf ELF** in the host mount namespace through an
explicit compatible glibc external loader and normal library search path. Clear
`LD_PRELOAD`, `LD_AUDIT` and the obsolete host-prefix variable; never patch ELF,
interpreter/RPATH or pretend its namespace is the host. AMA core/launcher remain
FHS processes. This AMA path does **not** install a global conventional loader
alias or require Defender to be enabled.

Support only explicit percentage mappings (CPU, available/used memory, root used
disk) plus journal. Generate them from actual IMDS/native DCR cache with local
source/facility subsets; reject unknown mappings. Use a managed base-XML receipt,
real identity preflight, bounded missing-association failure and dependent-only
cache refresh. Preserve runtime-disabled preinstallation, with explicit unsupported
acknowledgement; boot activation remains off unless separately enabled.

## Security and evidence

The collector now sees the real host mounts and runs with the selected service's
privilege, not FHS mount isolation. The loader's normal ABI selection is not a
vendor-check bypass or security sandbox; consumers must review this broadened
visibility and immutable loader/library provenance. No host-wide path alias or
fake filesystem/kernel data is introduced by this AMA decision.

On 2026-12-03, one NixOS 26.05 / Linux 6.18.63 x86_64 Azure test compared the
physical-root gauge to the host and passed selected ingestion, full module reboot,
live DCR change, public version cycle, removal and missing-identity/association
cases. This is not arbitrary counter coverage, safe unattended fleet updating or
vendor support. Offline CI checks preparation/drift/reboot and genuine IMDS
failure, never simulated cloud success. Removal retains state for review.
