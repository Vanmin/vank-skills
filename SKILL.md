---
name: vank
description: Route software engineering tasks to Vank's coding skills when the user invokes Vank, asks which vk skill fits, or needs several engineering workflows coordinated.
---

# Vank

Choose by the requested outcome. If the user asks **which skill to use**,
recommend one and stop. A skill name in a question or code sample is not an
invocation. For an explicit invocation such as `$vk-work` or `/vk-review`,
go straight to that child.

| Requested outcome | Child |
| --- | --- |
| Explain a programming concept or engineering trade-off | [vk-question](vk-question/SKILL.md) |
| Trace existing code or explain a repository without edits | [vk-read](vk-read/SKILL.md) |
| Produce a repository or module roadmap | [vk-roadmap](vk-roadmap/SKILL.md) |
| Turn engineering requirements into an executable prompt DSL | [vk-request](vk-request/SKILL.md) |
| Evaluate backend data flow, IO, concurrency or dependencies | [vk-restrict](vk-restrict/SKILL.md) |
| Check service layers, domain errors and business rules | [vk-backend-quality](vk-backend-quality/SKILL.md) |
| Scaffold a new Go/Gin service | [vk-gin-init](vk-gin-init/SKILL.md) |
| Implement, debug, refactor, test, retest or handle acceptance | [vk-work](vk-work/SKILL.md) |
| Review changed code and identify regressions | [vk-review](vk-review/SKILL.md) |
| Prepare a commit, check push scope or run `vkpush` | [vk-submit](vk-submit/SKILL.md) |
| Coordinate multi-skill iOS development | [vk-ios-agents](vk-ios-agents/SKILL.md) |
| Maintain this coding skill package or its installation | [vk-skill-man](vk-skill-man/SKILL.md) |

For overlapping or multi-step requests, consult [routing examples](references/routing.md).
If the engineering goal is unclear, ask for the missing decision. Leave unrelated
tasks outside Vank.

Read the selected child's `SKILL.md` and the [shared contract](shared/vk-core-contract.md)
once. Follow the child through verification and report its result. Load other
skills only for requested steps or applicable checks. Respect read-only requests.
Commit, push and deploy each require authorization for that action.

For installation and maintenance see [governance](references/governance.md).
For optional project context see [contract](references/contract.md).
