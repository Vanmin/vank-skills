---
name: vk-work
description: Implement or repair software, refactor code, run focused tests or retests, and handle engineering acceptance feedback. Use for authorized changes and verification. Use vk-review for a diff review alone.
---

# Implement and verify

Load [the shared contract](../shared/vk-core-contract.md). Identify the
requested action before choosing how much process it needs.

## Start at the requested step

| Request | Action and stopping point |
| --- | --- |
| Implement | Map the requested behavior and boundaries. Change the smallest complete path and its tests. |
| Repair | Reproduce the symptom or isolate the failing branch. Verify the same case after fixing it and check an adjacent case. |
| Refactor | Establish the behavior to preserve. Compare the same checks before and after. Avoid mixing functional changes into cleanup. |
| Test or retest only | Run the requested checks on the identified build. Report failures and evidence. Do not edit product code without repair authority. |
| Acceptance or feedback | Resolve the criteria and tested version. Record the user's actual decision. Distinguish a defect from a changed requirement before reopening work. |

Read repository instructions, relevant code and existing tests. In Git,
capture branch, HEAD, staged and unstaged changes, including untracked files.
Protect unrelated edits. When a request DSL exists, use its scope, exclusions,
task dependencies, constraints and success criteria. Resolve conflicts against
the current user request and repository evidence. Preserve unresolved assumptions.

## Scale by impact

- **Trivial** — isolated internal change with no behavior or boundary change.
  Make the edit, run a focused check, inspect the diff and report. No extra
  workflow files or run log by default.
- **Standard** — feature, behavioral fix or substantive refactor. Use the
  [implementation workflow](references/workflow.md). A small diff can still
  change a public contract.
- **High-risk** — money, authorization, private data, concurrent mutation,
  migrations, transactions or message delivery. Include failure and recovery
  behavior in the design and verification. For backend work read the
  [detailed guardrails](../vk-restrict/references/backend-scheme-guardrails.md).
- **Long-running** adds [resume and coordination](references/long-running.md)
  to the applicable risk level. Duration never lowers the risk classification.

## Load only relevant checks

- For backend data flow, IO, concurrency or dependency changes, apply
  [vk-restrict](../vk-restrict/SKILL.md) before choosing a design. Translate
  the concrete risks into constraints and checks.
- For backend handler, service, domain, repository, error mapping or worker
  business logic, apply [vk-backend-quality](../vk-backend-quality/SKILL.md)
  before editing and after each change. Skip this gate for pure scripts,
  fixtures, configuration, frontend work and renames.
- For backend behavior use the [verification matrix](references/verification-matrix.md).
  For Apple platform code use [Swift guidance](references/swift/README.md).
  For other stacks use repository conventions and available language-specific
  [references](references/README.md). Missing optional references do not block work.
- Only after local verification of nontrivial changes, consider the
  [gstack bridge](../references/gstack-bridge.md) for changed web flows,
  requested extra security review or authorized release operations.

## Evidence and handoff

For functional work, including retest and acceptance, follow the
[delivery workflow](../shared/delivery-workflow.md) and
[document lifecycle](../shared/document-lifecycle.md). Reuse the canonical
requirement and linked findings. If none exists for a functional change,
create a concise local requirement in `./vk/request/`. Keep internal-only
edits lightweight. Respect explicit no-write scope and report any unsaved
handoff separately.

Apply [verification policy](../shared/verification-policy.md) before repeat
checks. Stop at two automatic repairs per root cause by default or sooner
without progress. Reuse valid evidence and record remaining uncertainty.
Keep one `./vk/work/checkpoint.md` for resumable work. Follow shared hygiene
for accidental staging with `git restore --staged -- vk/`.

Use the shared result contract. Start with a summary card, then report the
observable change, checks and gaps. Passing tests alone leave delivery pending
acceptance. Use [vk-submit](../vk-submit/SKILL.md) only for requested Git actions.
