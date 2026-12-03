# 09 — Questions for Microsoft

These are neutral requests for clarification, not approval, support or legal
assertions. The independent layer preserves original vendor bytes, truthful
NixOS/kernel identity and native licence/integrity/tamper/platform checks.
The official AMA extension still refuses NixOS (exit 51); independent launch is
not a claim that extension installation succeeded.

## Observed technical context — 2026-12-03

One isolated NixOS 26.05 / Linux 6.18.63 x86_64 Azure test passed AMA selected
CPU/memory/root-disk percentage/journal ingestion, module reboot, live DCR change,
public version cycle, removal and missing-identity/association cases. Root disk
required unchanged vendor Telegraf through an external loader in host mounts.

MDE native-host mode quarantined two distinct host EICAR downloads automatically,
the second after reboot, with licensed/healthy status and vendor-selected unchanged
eBPF object. Normal libelf resolution and discovery of the actual host PAM inode
at a fixed path were prerequisites. FHS had missed host interception. SDK status
warnings remain; local success does not establish a supported matrix or protection.
Cloud lastSeen did not advance, a bounded hunting query was empty and its process
stimulus had a fixture error; sustained cloud EDR and Azure/Defender for Cloud
correlation are not validated.

## Supported standalone integration contract

Can Microsoft support or document a byte-preserving standalone/NixOS route,
including truthful OS identity, actual host namespaces, non-FHS library/PAM and
kernel-config discovery, normal lifecycle ownership, cloud telemetry and Azure
resource correlation? Configurable paths and clear diagnostics could avoid our
host-wide conventional interpreter, read-only vendor bind and actual-host PAM
alias. Are these compatibility arrangements acceptable under the supported
integration/security contract without changing native checks?

Which cold-boot, native DCR refresh, identity-change, upgrade/rollback/removal and
offboarding contracts should independently supervised AMA follow? What precise
least-privilege identity/association permissions apply for each destination? The
tested association route used no workspace key or broad guest Reader/Contributor
or speculative metrics-publisher role.

## Authoritative release feed and signed hashes

The observed public publisher `Plugins` channel currently lists AMA through
1.46.1 with explicit anonymous archive mirrors; discovery is already technically
possible without a perpetual Azure VM. This is observation, not a durable API
promise. Separately listed `InternalPlugins` 1.47.0 was not authorised for the
selected rollout and was not executed; public reachability is not eligibility.

Can Microsoft document an authoritative eligible-channel/rollout/withdrawal feed,
release notifications and supported polling guidance, and provide signed hashes
or signed manifests plus signing-key lifecycle? Our mirror/archive SHA256 values
are project-computed pins, not publisher-authenticated signatures. Original file
manifests and HTTPS agreement are additional checks, not a signature chain.

## Terms and attribution

Please distinguish end-user fetch/run, build-time unpacking, source-only fetch
recipes, private closures/caches and image/package redistribution, including hosted
CI. What notices/attribution, update/expiry obligations and trademark wording apply?
Apache licensing of the extension wrapper does not license proprietary payload
redistribution. Public downloadability and Nix unfree acceptance grant no rights.

Only published terms and explicit vendor/owner decisions can settle those issues;
this community project cannot grant licences, certify support or promise coverage.
