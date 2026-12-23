---
name: vk-submit
description: Inspect staged changes, rehearse a submission, commit selected work or push authorized commits. Use for Git submission and vkpush requests.
---

# Submit a verified change

Load [the shared contract](../shared/vk-core-contract.md). Work in the target
repository. Set `VANK_HOME` to this skill's resolved parent directory.

## Identify the authorized action

| Request | Scope |
| --- | --- |
| Check readiness | Read Git status and staged diff. Report blockers without staging or writing records. |
| Written rehearsal | Generate the requested report under `vk/`. Leave product files, ignore rules and index unchanged. |
| Commit only | Stage only authorized changes, check the index, then run `git commit`. |
| Push existing commits | Inspect outgoing commits and destination. Push the authorized branch without creating a commit. |
| Commit and push | Verify both the staged change and outgoing history. Use `vkpush` only for the current branch on `origin`. |

Vank handles ordinary submission. Use only one owner for an explicitly
authorized release. A request to submit never establishes acceptance.

## Preflight

1. Inspect `git status --short --branch`, `git diff` and `git diff --cached`.
   Compare staged paths **and hunks** with the requested change. Preserve
   unrelated staging and partial files. Avoid blanket staging. If scope is
   mixed, isolate the intended change or report why it cannot be separated.
2. Verify the intended branch and Git identity. Before a push check the
   remote and all commits that would be published. Stop on an unintended
   destination or extra commits. Do not force-push or change identity.
3. Reuse [applicable verification](../shared/verification-policy.md).
   For functional work, verify the [current delivery gate](../shared/delivery-workflow.md)
   and [document synchronization](../shared/document-lifecycle.md) including
   remaining findings. Submission can proceed while acceptance is pending
   when authorized. Do not change acceptance status to permit submission.
4. For a new commit, verify the exact index just before committing. Run the
   checker below. It blocks an empty index, staged local records other than
   removal, and unstaged work outside `vk/` and `.gitignore`. It cannot
   decide whether staged code belongs to the requested change.

```bash
python3 "$VANK_HOME/vk-submit/scripts/check_vkpush_scope.py" --repo-root .
```

## Records and rehearsal

Keep clean checks inline. For actual submission, material safety findings,
a requested report or a handoff, prepare one local record. Reuse its path
on retries with `--record-file vk/submit/<existing>.md`. Choose **one**
command. The rehearsal already prepares a record.

```bash
python3 "$VANK_HOME/vk-submit/scripts/prepare_submit_record.py" --repo-root .
python3 "$VANK_HOME/vk-submit/scripts/prepare_submit_dry_run.py" --repo-root .
```

A prepared file alone proves no gate passed. For a rehearsal read
`review_exit_code`, `final_scope_exit_code` and the manifest. Exit 1 indicates
a helper error, 2 an empty index and 3 blocked paths. A baseline is a scan
of working files, not proof of the staged snapshot's behavior. Stop after
reporting for a rehearsal. Follow shared Git hygiene before unstaging any
accidental records with `git restore --staged -- vk/`.

## Execute and verify

The pinned command below **commits and pushes**. It runs the bundled checker
and never stages files. Fallback to `$VANK_HOME/vk-submit/scripts/vkpush`.

```bash
"$HOME/.local/bin/vkpush" fix "describe the change"
```

Verify the actual commit ID, branch and post-action status. If the commit
succeeded but push failed, preserve the commit and diagnose the push.
Retry only the authorized push after verifying its destination and range.

Follow the shared result contract with a summary card. Report what ran,
what remains local, verification, blockers, record path when applicable,
and any pending requirement or review state.
