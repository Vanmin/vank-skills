---
name: vk-backend-quality
description: Check backend business logic during implementation or service diff review. Cover layer boundaries, typed errors and states, readability, reuse and contract tests. Exclude simple scripts and tooling.
---

# Backend business logic

Load [the shared contract](../shared/vk-core-contract.md) and the
[business-layer rules and severity model](../shared/backend-business-quality.md).
Use the relevant [code-quality rules](references/code-quality-rules.md)
when authoring, assessing complexity or simplifying code.

Apply to changes in handlers, services, domain state, repositories,
transport mapping and business effects, including production workers,
scheduled jobs and consumers. Skip incidental tooling, fixtures,
configuration, renames, pure frontend work and schema-only migrations.
Use [vk-restrict](../vk-restrict/SKILL.md) separately when IO, consistency,
concurrency or dependencies change.

## During implementation

1. Identify the local layers, feature organization, response envelope,
   existing error mapping, shared operations and test conventions. Define
   the changed use case's preconditions, permitted transitions, errors,
   side effects and retry behavior before editing.
2. Follow the [layer contract](../shared/backend-business-quality.md)
   through the affected path. Keep business transitions in the use case,
   database details in the repository and response formatting in transport.
   Translate causes to stable domain errors and safe client responses.
3. After each coherent change check blocking rules before continuing.
   Address required repairs before acceptance. Apply optional cleanup only
   after passing targeted checks and recheck affected behavior afterward.

## During review

Inspect the diff and callers without implementing fixes unless requested.
Check the same business rules using the evidence below. For each finding
give a stable `BL-*` or `CQ-*` ID, severity, location, failure scenario,
impact and smallest correction. Combine duplicate symptoms of one cause.
Distinguish a suggested test from a passing test.

## Evidence by boundary

| Changed behavior | Demonstrate |
| --- | --- |
| Service decision | Valid and invalid state transitions. A rejected operation leaves state and side effects unchanged. |
| Repository classification | Relevant missing, conflict or infrastructure errors map correctly and preserve the internal cause. |
| Transport mapping | Status, business code and safe message match the public contract. Raw driver details stay internal. |
| Retryable business action | A repeated call preserves the intended number of writes and external effects. |

Return evidence inline to the owner. For standalone checks use the shared
result contract and a short summary card. Store only warranted records in
`./vk/backend-quality/`. Follow shared hygiene for accidental staging with
`git restore --staged -- vk/`.
