---
name: vk-restrict
description: Evaluate backend designs or changes that affect data flow, storage, concurrency, IO or downstream dependencies. Turn risks into concrete constraints and checks for implementation or review.
---

# Backend design checks

Load [the shared contract](../shared/vk-core-contract.md). Apply to the
affected backend path. Skip pure frontend, naming, tooling and local edits
that leave backend boundaries unchanged. For application layering and error
mapping use [vk-backend-quality](../vk-backend-quality/SKILL.md).

## Trace three aspects of the changed path

1. **Data flow.** Trace input, authorization, reads, writes, acknowledgement,
   asynchronous effects and recovery. Identify who owns each state transition,
   what is durable at success, and what a duplicate or reordered request does.
2. **IO.** Count round trips per request, page or job. Distinguish bounded
   page loops from per-item IO. Check scan limits, batching, query shape,
   cache lifetime and invalidation where applicable. Identify how cost grows
   with rows, fan-out and retries. Use actual limits or mark them unknown.
3. **Dependencies.** For each required downstream, identify timeout, retry
   owner, cancellation, saturation, fallback and user-visible failure.
   Inspect compatibility with existing callers. For public traffic check
   abuse controls, rate limits, degradation, observability and latency.

Prioritize wrong state, data loss, unauthorized access and duplicate effects
before performance. For complex, high-risk or public paths use the relevant
[detailed guardrails](references/backend-scheme-guardrails.md). A rule needs
applicability, concrete impact, allowed exceptions and verification evidence.
Preserve the existing architecture unless a requested outcome requires change.

## Turn each risk into a check

For example, a worker may time out after committing a write but before
acknowledging the message. Identify the deduplication key and transaction
boundary. Replay the same message in a controlled test and verify one durable
change and one intended downstream effect. Report untested behavior explicitly.

| Caller | Return to the owning workflow |
| --- | --- |
| `vk-request` | Embed relevant constraints, unresolved assumptions and checks in the existing DSL sections. Avoid invented storage or capacity targets. |
| `vk-work` | Apply constraints before locking the design. Resolve blocking risks before affected changes. Carry the checks into the verification plan. |
| `vk-review` | Cite the changed path, failure trigger, impact and missing evidence. Label inferred design assumptions. Keep the review read-only. |

When embedded, provide findings inline without repeating the caller's workflow.
When invoked directly, use the shared result contract with a summary card,
applicable constraints, risks and required evidence. Keep reusable findings
under `./vk/restrict/` only when warranted. Follow shared hygiene for
accidentally staged records with `git restore --staged -- vk/`.
