# 02 — Concepts and how it works

## Three different layers

1. **Acquisition** pins public vendor URLs and fixed-output hashes. The AMA
   extension archive supplies the payload, but the extension installer is not
   used. Defender comes from its public package distribution. Downloaded vendor
   software is not re-licensed by this repository.
2. **Packaging** copies native files unchanged into Nix outputs and constructs
   FHS AMA core/launcher and explicit host/native launch environments. It does not
   patch interpreters, RPATHs or ELF bytes,
   run distribution maintainer scripts, or repackage vendor archives for release.
3. **Runtime integration** is independently written NixOS/systemd configuration,
   a Monitor launcher and a DCR-to-local-collector generator. It supplies paths,
   writable state and a real VM identity; it does not pretend NixOS is Ubuntu.

## Why not the extension?

The official AMA VM-extension installer rejected NixOS with exit code 51 in the
original experiment. Reusing the unchanged native agent with an independent
launcher is distinct from making that extension support NixOS. Keeping binaries
unchanged is an integrity property, **not** a vendor compatibility guarantee.

## Identity is configuration; tokens are secrets

Monitor uses a genuinely enabled system identity or the real public client UUID
of a UAMI already attached to the VM. Native AMA processes obtain temporary credentials
via the Azure instance metadata protocol; the preparation script supplies the
real identity selection and the generator reads actual VM metadata. A client UUID is not a token, subscription
identifier or workspace key. Identity assignment and DCR association happen
outside this module; the module creates no Azure resources or roles.

Defender onboarding material is runtime-only private input. Passing it through
Nix text, derivation arguments or a flake input would expose it in the world-
readable store. A runtime pathname is safe only when the file itself is provisioned
outside the store with suitable permissions.

## Discovery proposes source changes, not deployment

Three explicitly listed regional publisher manifests must agree. Only `Plugins`
is eligible: `InternalPlugins` is deliberately excluded. Newest public payloads
are streamed from two listed archive mirrors and must have equal computed SHA256
values. This is a reproducibility/TOFU signal, **not a publisher signature or an
independent publisher hash**. A human-reviewed PR can now propose pins, release
metadata and changelog entries, with new tuples explicitly marked not runtime
tested. A maintainer reviews licensing, native-byte checks and runtime evidence
before merging; a separate manual release workflow grants no deployment authority. See [the full procedure](acquisition-and-updates.md).

## Host namespaces and aliases are explicit, not isolation guarantees

AMA root-disk collection runs original Telegraf through an external loader in
host mounts; AMA core remains FHS and needs no global interpreter alias. Defender
native-host opts into a host-wide conventional interpreter, read-only original
vendor path and alias of the actual host PAM inode, with real libelf dependency.
Foreign paths/drift refuse; no PAM-policy replacement or fake kernel data is used.
FHS Defender is diagnostics only and cannot provide host real-time protection.
Read the [Monitor](adrs/0005-monitor-host-disk-collector.md) and
[Defender](adrs/0006-defender-native-host.md) decisions before enabling. The local
native test passed including reboot, but cloud EDR/Azure correlation did not;
local success does not mean protected.

## Deliberate absence of bypasses

There are no licence bypasses, synthetic distro identities, forged health output,
tamper overrides or vendor-check disabling patches here. A vendor refusal or
uninitialised eBPF backend is a failure to investigate or stop at, not a condition
to hide by making a service appear healthy.
