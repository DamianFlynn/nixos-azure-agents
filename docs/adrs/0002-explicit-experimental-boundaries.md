# 0002 — Explicit activation and separate evidence boundaries

- Status: Accepted
- Date: 2026-12-03
- Decision owner: Damian Flynn

## Context and options

Installing an agent can transmit telemetry, consume licensed services or imply
protection that is not present. Enabling services automatically or treating an
active daemon as a runtime pass would hide those differences.

## Decision

Keep both agents off by default. Require unsupported-platform acknowledgement
for declarative activation and runtime path inputs for private onboarding data.
Expose an install-without-boot-activation Monitor mode for an external host
controller, not as implicit consent. Document Monitor's tested ingestion profile
separately from packaging lifecycle and Defender's unresolved real-time failure.

## Consequences and verification

Consumers must provide resources, consent, real identity and runtime inputs.
Evaluation and VM checks cover default-off behaviour; separate controlled Azure
experiments are needed for ingestion, cold boot, updates and protection. Defender
onboarding/definitions/on-demand success does not establish real-time protection.
See [operations](../06-operations.md) for the actual evidence boundary.
