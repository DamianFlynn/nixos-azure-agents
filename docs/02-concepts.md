# 02 — Concepts and how it works

## Three different layers

1. **Acquisition** pins public vendor URLs and fixed-output hashes. The AMA
   extension archive supplies the payload, but the extension installer is not
   used. Defender comes from its public package distribution. Downloaded vendor
   software is not re-licensed by this repository.
2. **Packaging** copies native files unchanged into Nix outputs and constructs
   FHS launch environments. It does not patch interpreters, RPATHs or ELF bytes,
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

Monitor uses the real public client UUID of a user-assigned managed identity
already attached to the VM. Native AMA processes obtain temporary credentials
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

## Deliberate absence of bypasses

There are no licence bypasses, synthetic distro identities, forged health output,
tamper overrides or vendor-check disabling patches here. A vendor refusal or
uninitialised eBPF backend is a failure to investigate or stop at, not a condition
to hide by making a service appear healthy.
