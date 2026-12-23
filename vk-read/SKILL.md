---
name: vk-read
description: Trace a code path, locate an implementation, or explain how an existing repository works using file and symbol evidence. Use for read-only engineering questions.
---

# Read existing code

Load [the shared contract](../shared/vk-core-contract.md). Keep source files
unchanged. Propose improvements only if requested.

## Match the reading depth to the question

- **Single behavior or symbol** — start at the named function, route, error,
  test or configuration key. Follow only the callers and dependencies needed
  to explain the observed result. Stop when the decisive branch and its
  inputs and effects are clear.
- **Module or repository overview** — establish the stack from manifests and
  entry points. Identify major modules, their responsibilities and dependencies.
  Follow one representative flow through its data models, configuration and
  side effects. Expand into other flows only where they change the answer.
- **Uncertain behavior** — check relevant tests, defaults, overrides and error
  paths. Distinguish code evidence from inference and runtime facts that
  remain unverified. Avoid guessing the author's intent.

Use the shared result contract with a short summary card. Lead with the
answer and cite file paths and symbols or line numbers. Show a call chain
when it helps. Call out any missing evidence that could change the conclusion.

## Reading notes

Keep short traces inline. An explicit read-only or no-write request also
excludes notes, migrations, ignore-file edits and Git index changes.

For a requested handoff or reusable architectural finding, follow the
[document lifecycle](../shared/document-lifecycle.md). Update the same
summary for the target and goal, using `./vk/read/READ_SUMMARY_<slug>.md`
for new notes. Include the baseline, scope, relevant modules and flows,
decisions, unresolved questions and change history. Apply shared Git hygiene
only when writing a record. For accidentally staged local records use
`git restore --staged -- vk/`.
