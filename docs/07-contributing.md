# 07 — Contribution workflow and validation

## Workflow

```mermaid
flowchart TD
  Idea[Sanitised issue or proposal] --> Boundary[Check unsupported scope and licensing]
  Boundary --> Branch[Small feature branch]
  Branch --> Change[Code, tests and docs]
  Change --> Record[Changelog and ADR when warranted]
  Record --> Local[Unit, artifact and link checks]
  Local --> PR[Pull request]
  PR --> CI[Hosted Linux evaluation, byte and VM checks]
  CI --> Review[Maintainer reviews trust and evidence]
  Review -->|changes needed| Change
  Review -->|approved and checks pass| Main[Squash merge to main]
  Main --> Release[Separately reviewed source-only release if authorised]
```

## Start safely

Clone your fork and branch from current `main`. Inspect the current sources and
[ADRs](adrs/00-index.md) before changing architecture. Keep runtime test data
synthetic; a redacted customer fixture can still reveal structure and identity.
Do not commit vendor downloads, compiler output, Python bytecode or generated
local configuration. `.gitignore` is convenience; the tracked-source gate is the
enforcement check, including files added with `git add -f`.

## Add/change a package or module

State its vendor source/terms, payload integrity boundary and activation
contract. Keep native binaries unchanged and preserve notices. Add negative
opt-in/assertion tests; prefer runtime pathnames for private material. If
upstream checks refuse the host, report that rather than bypassing them. A new
architecture, data flow or support boundary needs an ADR and relevant diagrams.

## Tests

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 tests/test_collectors.py runtime/generate-collectors.py
python3 -m unittest discover -s tests -p test_discovery.py -v
python3 -m unittest discover -s tests -p test_source_tree.py -v
python3 -m unittest discover -s tests -p test_release.py -v
python3 tools/release.py validate
python3 tools/check-source-tree.py
python3 tools/check-doc-links.py
nix flake check --no-build
nix flake check -L
nix build .#azure-monitor-agent .#mdatp --no-link -L
```

CI also copies `tests/consumer-flake.nix` into a disposable directory and evaluates
a consumer of the public URL at the actual PR-head/main revision. It disables Nix
access tokens, netrc and interactive Git credentials, checks the followed nixpkgs
input and verifies both agents are disabled. This proves anonymous source/module
evaluation, not native runtime operation or vendor redistribution rights.

Use hosted Linux/KVM when the local host cannot run these Nix outputs. Never put
Azure credentials into fork CI. The PR workflow uses read-only permissions and
no privileged `pull_request_target` execution. A passing test run is packaging
evidence; any live-cloud validation requires a separately approved isolated
experiment and sanitised findings.

## Documentation authoring

Number reader-oriented guides and link them from `00-index.md`. Keep headings,
relative links, shell/Nix fences, and Mermaid diagrams small and readable.
Diagrams explain exact boundaries; decorative artwork must not imply vendor
certification. Label proposals, observations and verified results distinctly.
Update README status and operations together when evidence actually changes.

## Review and history

Explain source, behaviour, tests, limitations and licensing impact in the PR.
Do not rely on a private PR/issue link as the only rationale. Write commit
messages that remain useful after a squash merge or repository migration.
Contributions become public history; remove sensitive material **before**
committing it. Secret deletion at the tip does not remove older reachable blobs.
