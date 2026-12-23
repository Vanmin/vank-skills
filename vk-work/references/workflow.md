# Implementation workflow

Use the sections that apply to the current step. Resume at the first
unresolved decision. Preserve earlier evidence that still applies.

## Establish a checkable contract

- Translate the requirement into inputs, observable results and invariants.
  Map each required criterion to a check. Identify dependencies, compatibility
  and failure behavior. For high-risk state changes, identify the durable
  write, retry semantics and how to recover before editing.
- Resolve the current requirement and prior findings for functional delivery.
  Use [the ledger](../../shared/delivery-workflow.md) before development.
  Existing authorization can confirm scope. Record actual transitions from
  `ready` to `in_progress` without manufacturing approval.
- For a bug, try a minimal failing example on the initial baseline. If it
  cannot run, identify the missing dependency or evidence. Preserve the
  distinction between a code inference and an observed failure.

## Change and verify

1. Follow one affected path end to end, including the nearest existing
   tests. Implement a coherent change with the project's existing patterns.
2. Prefer a regression test that fails for the original reason and passes
   on the fix. Cover the changed boundary, including an error or edge case.
   For UI changes check the affected interaction and relevant empty,
   loading or error states. For internal refactors compare observable outputs.
3. Start with the smallest reliable test. Broaden for shared dependencies,
   compatibility, discovered failures or required project checks. Record the
   command, baseline and actual outcome. A build verifies compilation only.
4. On failure, isolate code, fixture or environment causes before retrying.
   Preserve failures and evidence per [verification policy](../../shared/verification-policy.md).
   Never replace a required integration check with a mock and claim it passed.
5. Compare the final diff to the initial workspace, including generated
   files and untracked tests. Check for accidental scope changes and whether
   earlier results still apply after the last edit.

## Functional handoff

Enter `testing` when implementation is ready and required criteria have test
cases. Append individual attempts, issue IDs, repair evidence and retest
runs. Sync linked reviews in place. Use the project's mapped equivalent or,
from the target repository, run the current gate and the next applicable gate:

```bash
python3 "$VANK_HOME/vk-request/scripts/check_delivery_lifecycle.py" "$REQUIREMENT"
python3 "$VANK_HOME/vk-request/scripts/check_delivery_lifecycle.py" "$REQUIREMENT" --gate completed_pending_acceptance
```

Required tests must pass on the current scope and baseline with no open
blockers before `completed_pending_acceptance`. Record `accepted` only on
explicit user acceptance or a previously agreed mechanism. Preserve partial
results. For failed acceptance reopen the affected scope, repair and retest
before reacceptance. Enter `completed` only after document synchronization,
remaining-work checks, recorded closure and a passing completion gate.

If documentation or required verification is blocked, report the actual
implementation status and the outstanding gate. For handoff, pass the scope,
tested baseline, risks and canonical document links without duplicating logs.
