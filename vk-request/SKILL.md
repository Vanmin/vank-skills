---
name: vk-request
description: Turn software requirements into an executable coding prompt or task DSL with scope, dependencies and verification criteria. Return it inline unless a durable engineering spec or handoff is needed.
---

# Engineering requirements

Load [the shared contract](../shared/vk-core-contract.md). Produce the requested
prompt or specification. Writing a plan does not authorize executing it.

## Build the DSL

1. Extract the observable goal, scope and exclusions, existing behavior,
   dependencies, constraints and evidence needed for success. Use repository
   conventions where available. Label unknowns `TBD` and necessary, reversible
   assumptions `ASSUMPTION:`. Ask only about gaps that change scope, behavior,
   architecture or acceptance. Do not guess SLOs, storage or permissions.
2. Fill [the template](references/prompt-dsl-template.md) in English, keeping
   the `SYSTEM:` header, chapters 0–14 in order, the finite execution loop
   and `END TEMPLATE`. Replace every field. Keep the template identifier.
   See [examples](references/examples.md) only if the mapping is unclear.
3. Use one execution path and one owner for straightforward work. Start from
   the current project state. For a repair, start with a reproduction, then
   the smallest change and a regression check. For a feature, choose the
   smallest testable behavior. Name actual dependencies in the task graph.
   Expand roles, pipelines and later phases only when the work requires them.
4. For backend design, apply [vk-restrict](../vk-restrict/SKILL.md) to relevant
   IO, consistency, compatibility and failure paths. Put constraints and tests
   in existing chapters. Use [verification policy](../shared/verification-policy.md)
   to bound repairs and reuse current evidence.
5. Connect every required outcome to a task and an observable check. Cover
   failure paths that could break the contract. Explicitly distinguish
   proposed checks, prior evidence and results from this run.

## Validate and deliver

Validate the bare DSL body. For an inline result pipe it to the first
command below. For a saved DSL use the second. Set `VANK_HOME` to the
resolved package root and run from the target project.

```bash
python3 "$VANK_HOME/vk-request/scripts/validate_request_doc.py" -
python3 "$VANK_HOME/vk-request/scripts/validate_request_doc.py" "$DOCUMENT"
```

Use the shared result contract with a short summary card. Return the DSL in
a fenced block or link the requested file. Include key assumptions and
the actual validation result. A structural pass does not verify the product.

## Durable files only

Save a new DSL only for a requested file or cross-session handoff. For
changes to an existing canonical requirement follow the
[document lifecycle](../shared/document-lifecycle.md). Respect its native
format. For local files under `./vk/request/`, pipe the current body without
frontmatter or managed history to **one** of these commands.

```bash
python3 "$VANK_HOME/vk-request/scripts/save_request_doc.py" \
  --title "$TITLE" --source-request "$REQUEST"

python3 "$VANK_HOME/vk-request/scripts/save_request_doc.py" \
  --path "$DOCUMENT" --expected-revision "$REVISION" --change-summary "$CHANGE"
```

- Resolve the existing path or `--task-id` before saving. Use the last read
  revision (1 for legacy unversioned files). On conflict, reread and reconcile.
  Use `--new` only for an independent matter. Meaningful changes keep history
  and advance the revision. A new iteration requires `--iteration` and
  `--iteration-summary`.
- For functional handoff follow the [delivery workflow](../shared/delivery-workflow.md).
  Preserve its ledger outside the DSL chapters, including test, issue and
  acceptance history. Use `--format requirement` for concise local requirements
  with a ledger. Validate these with the lifecycle checker instead of the DSL
  checker. Update `--status` with the matching event, `--evidence` for verified
  implementation and `--acceptance-evidence` for actual acceptance.
- Keep local records out of Git. Follow shared hygiene for accidental staging
  with `git restore --staged -- vk/`.
