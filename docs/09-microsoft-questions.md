# 09 — Questions for Microsoft

These are requests for clarification, not statements of approval or policy.

1. Is independent source-only packaging of unchanged AMA/MDE native payloads for
   NixOS permissible under the current terms? What attribution and acquisition
   obligations apply? How do consumer-built images and binary caches differ?
2. Is an independently written AMA launcher on a truthful unsupported OS an
   acceptable experimental integration, and what boundary must documentation
   state? No extension-installer checks are patched here.
3. Can the public AMA publisher channel expose an authenticated payload digest
   or signature and stable documented discovery endpoint? Our multi-mirror hash
   agreement is project-computed TOFU, not publisher-authenticated provenance.
4. Which kernel, namespace, FHS, library and eBPF assumptions prevent MDE
   real-time collection on NixOS, and is there a supportable remediation path
   that does not alter native bytes or defeat tamper/platform checks?
5. Which lifecycle/diagnostic contracts are supported for an independently
   managed AMA process tree: cold boot, DCR refresh, identity changes, upgrades,
   rollback and graceful offboarding?
6. What least-privilege managed-identity/association permissions are required for
   each destination? The tested Monitor path used no workspace key or broad
   guest Contributor/Reader/Metrics Publisher grant.

Only Microsoft's published terms and explicit answers can settle licensing or
support commitments. This project cannot grant rights or certify an answer on
Microsoft's behalf.
