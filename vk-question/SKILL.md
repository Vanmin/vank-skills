---
name: vk-question
description: Explain programming concepts, compare software engineering approaches, or reason about a technical trade-off without changing a repository.
---

# Engineering questions

Load [the shared contract](../shared/vk-core-contract.md). Use its shared result
contract and keep the summary card short.

- Answer the specific engineering question first. When comparing options, state
  which constraint drives the choice and when the recommendation would change.
  Use a small code example only if it clarifies the behavior.
- Distinguish known behavior from version-dependent assumptions. For claims
  about a particular codebase, use [vk-read](../vk-read/SKILL.md) to verify the
  relevant path. Leave edits to [vk-work](../vk-work/SKILL.md) when requested.
- Keep routine answers inline. Save reusable decisions under `./vk/question/`
  only when warranted by the shared policy. Respect read-only scope.
  If a local record was staged by mistake, use `git restore --staged -- vk/`.
