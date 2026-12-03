# Security policy

## Supported versions and limitations

This experimental community project has no stable release or support SLA.
Review targets current `main` only. Microsoft does not support these NixOS
integrations. Defender real-time interception failed in the last tests and eBPF
was not initialised; do not rely on this project for endpoint protection.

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
