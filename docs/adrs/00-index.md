# Architecture decision records

ADRs preserve context, decision and consequences. Accepted decisions describe
this project's choices, not vendor support. Use the [template](template.md),
number new records sequentially, and supersede rather than silently rewriting.

| ADR | Status | Decision |
|---|---|---|
| [0001](0001-independent-unchanged-runtime.md) | Refined by 0005/0006 | Independent runtime, truthful identity and unchanged native bytes |
| [0002](0002-explicit-experimental-boundaries.md) | Accepted | Default-off activation and separate evidence boundaries |
| [0003](0003-human-reviewed-discovery.md) | Partly superseded by 0004 | Public multi-mirror observation and human-only adoption |
| [0004](0004-upstream-versioned-source-releases.md) | Accepted | Upstream-native per-agent source tags, packaging revisions and manual publication |
| [0005](0005-monitor-host-disk-collector.md) | Accepted | Original Monitor disk collector through an external loader in host mounts |
| [0006](0006-defender-native-host.md) | Accepted | Native Defender, real libelf/PAM prerequisites and host-wide alias risks |

Architecture is described using a compact [arc42-style guide](../03-architecture.md).
The [plan](../plan.md) records current scope and remaining authority boundaries.
