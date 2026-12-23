# Overlapping engineering requests

Use the [router](../SKILL.md) for the full list. Choose the owner of the
deliverable first. Read only the children needed for the current step.

## Explain or produce a file

- “How does optimistic locking work?” → `vk-question`. “Where does this repo
  check the version?” → `vk-read`. Start at the relevant symbol or caller.
- “Explain the module layout here” → `vk-read`. “Write a module roadmap” →
  `vk-roadmap`. A request for an explanation alone does not authorize editing
  `AGENTS.md` or writing a roadmap.
- “Turn this feature into a coding prompt” → `vk-request`. Return the DSL
  inline by default. “Build the feature” → `vk-work`. Reuse an existing spec
  when available. Avoid generating a full DSL as a prerequisite.

## Choose an implementation or review owner

- “Initialize a Gin service” → `vk-gin-init`. “Add a route to this service” →
  `vk-work`. If both are requested, verify the scaffold before adding the route.
- Use `vk-ios-agents` for coordinated iOS workflows. A single SwiftUI fix goes
  to `vk-work` with the Swift reference.
- For backend design alone use `vk-restrict` for IO and data flow or
  `vk-backend-quality` for service boundaries and error mapping. For a code
  change or diff review, `vk-work` or `vk-review` owns the task and loads
  applicable gates. A review alone never authorizes fixes.
- Only `vk-work` evaluates the optional [gstack bridge](gstack-bridge.md)
  after local verification when an entry criterion matches.

## Combine steps without expanding scope

For “review and fix”, carry specific findings from `vk-review` into `vk-work`.
Verify the repairs and reuse still-valid evidence. For “then commit”, pass the
verified scope to `vk-submit`. Keep push and deployment separate unless requested.
Follow the [delivery workflow](../shared/delivery-workflow.md) for functional
changes. A passing review, commit or push cannot establish acceptance.
