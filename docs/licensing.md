# Licensing and provenance (not legal advice)

Original recipes, independent launchers and documentation: MIT, see ../LICENSE.
No licence here applies to vendor binaries. Both payloads use `licenses.unfree`;
Microsoft's applicable customer/service agreements govern use. AMA use is tied to
active Azure Services. MDE requires appropriate server entitlement and has product
expiry. Public fetchability is not a redistribution grant or support statement.

Microsoft explicitly warns that repackaging Defender is unsupported and can cause
integrity/tamper/update failures:
https://learn.microsoft.com/en-us/defender-endpoint/linux-installer-script#deployment-process

Do not publish vendor packages, Nix closures, binary caches, release assets or
agent-bearing images on the strength of this repository. Even private multi-party
image sharing needs separate rights review. Owner/Microsoft must clarify automated
acquisition/hosted-CI/use rights and image-distribution terms before publication
of such artifacts; no such rights are asserted here. No detached signature-chain
verification is claimed: current provenance is authoritative publisher manifest
or vendor package repository via HTTPS, pinned SHA256 and original file checks.

## Source provenance and conservative attribution

Packaging and independent runtime helpers were imported from an internal research
prototype and reshaped for public-safe reuse, followed by a fixed reviewed
runtime hardening import. Public source history/changelog records the integration;
private experiment revisions are not a public dependency or evidence link.
No private evidence, lab/control-plane scripts or estate fixtures are included.

Open wrapper reference (not executed, not a licence for the native payload):
https://github.com/Azure/azure-linux-extensions/tree/80fe1ff825cd542c6fb48b57f9f250e04addab13/AzureMonitorAgent

Copyright Microsoft Corporation. Licensed under Apache License 2.0. Full licence:
[Apache-2.0.txt](Apache-2.0.txt). Runtime helper/package comments identify referenced
agent.py, DEB postinst and telegraf mapping locations. Environment/runtime and
collector mappings are independent reconstructions; conservatively retain this
attribution and Apache terms for any protectable derived mapping material. Changes:
independent Nix/systemd supervision, AMA FHS core plus original host Telegraf,
explicit native Defender ABI layout, narrow percentage-gauge/journal mappings,
actual IMDS identity and no wrapper installer/gate control flow. Host paths/aliases
are compatibility arrangements, not legal grants or native-check bypasses. Do not remove upstream copyrights/notices if copying further
wrapper source; add prominent changed-file notices and any applicable NOTICE.
No upstream NOTICE file was found at the referenced repository root; vendor
archives and packaged third-party notices remain untouched in the fetched output.

Microsoft trademarks remain their owners' property. This is unofficial, unsupported
community work; MVP affiliation is not product endorsement.
