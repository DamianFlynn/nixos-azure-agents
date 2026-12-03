# 01 — Getting started

## Scope and prerequisites

Use an x86_64-linux Nix-capable host for package builds. The module targets NixOS;
the Monitor runtime additionally expects an Azure VM with a managed identity.
Builds use network access to the pinned upstream archives. Native software is
unfree: review [licensing](licensing.md) before allowing it in your environment.
There is no vendor artifact cache or prebuilt image in this repository.

```sh
git clone https://github.com/DamianFlynn/nixos-azure-agents.git
cd nixos-azure-agents
export PYTHONDONTWRITEBYTECODE=1
python3 tests/test_collectors.py runtime/generate-collectors.py
python3 -m unittest discover -s tests -p test_discovery.py
python3 -m unittest discover -s tests -p test_source_tree.py
python3 tools/check-source-tree.py
python3 tools/check-doc-links.py
nix flake check --no-build
nix build .#azure-monitor-agent .#mdatp --no-link -L
nix flake check -L
```

The final command includes the Linux/KVM VM check and can take time. These checks
exercise packaging and generated configuration, not cloud ingestion or endpoint
protection. **A passing VM test is not a Defender real-time protection pass.**
Do not enrol a workstation merely to test package construction.

## Adopt into an existing flake

Follow the README input/module snippet and [consumer guide](04-how-to-use.md).
Let the input's `nixpkgs` follow the consumer's tested baseline. Commit the
resulting `flake.lock`; a branch URL resolves to a commit in that lock, not a
permanently stable branch. For repeatability use a reviewed commit revision; no
version tags have been published. Do not copy a private SSH URL into a public
consumer configuration.

## First decision

Monitor is suitable only for controlled evaluation with the stated evidence
boundary. Defender is experimental and must not be used as evidence that a NixOS
host has working real-time protection. If vendor support is a requirement, stop
and select a supported OS rather than disabling platform or integrity checks.
