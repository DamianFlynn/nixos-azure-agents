# Security policy

## Supported versions and limitations

This experimental community project has no stable release or support SLA.
Review targets current `main` only. Microsoft does not support these NixOS
integrations. Local real-time interception and eBPF worked in native-host mode in
one isolated test on 2026-12-03, including after reboot; cloud EDR freshness and
Azure-resource correlation are not validated. Experimental local success does
not mean protected; do not rely on this project for endpoint protection.

Native mode deliberately changes the host-wide conventional interpreter, adds a
read-only original vendor bind and aliases the actual host PAM library at a fixed
path; these are not authentication-policy substitutes or sandbox guarantees.
Review [ownership/cleanup and namespace risks](docs/adrs/0006-defender-native-host.md).
No native bytes or licence/platform/integrity/tamper/kernel checks are bypassed.

## Report privately

Use [GitHub private vulnerability reporting](https://github.com/DamianFlynn/nixos-azure-agents/security/advisories/new)
for vulnerabilities in this project's packaging or runtime integration. The
maintainer is [Damian Flynn](https://github.com/DamianFlynn); no personal email
address is required. If the private reporting form is unavailable, do not post
exploit details or secrets publicly. Wait for the channel to be restored; an
ordinary public issue may say only that the reporting channel is unavailable.

Include a minimal synthetic reproduction, affected revision and impact. Exclude
credentials, onboarding material, identifiers, private logs, vendor payloads and
customer data. There is no guaranteed response time or bounty.

For flaws in Microsoft products use the vendor's official security reporting
process, such as [MSRC](https://www.microsoft.com/msrc), rather than presuming
this community repository can fix native agents.

## Handling

Maintainers privately assess scope, coordinate a fix when possible and publish
an advisory after an appropriate disclosure review. Native-byte integrity,
licensing and tamper controls must not be bypassed as a remediation. A published
advisory does not convert an unsupported platform into a supported one.
