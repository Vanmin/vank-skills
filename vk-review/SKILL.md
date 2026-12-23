---
name: vk-review
description: Review a diff, commit, pull request or selected code for concrete regressions, correctness risks and missing tests. Report findings before making any requested repairs.
---

# Code review

Load [the shared contract](../shared/vk-core-contract.md). Keep review-only
work free of source edits, staging and submission. For an explicit no-write
request, keep all results inline.

## Establish the actual diff

- Honor a named commit, branch range, PR base, staged-only scope or explicit
  file list. For a branch review compare against the merge base. For local
  changes inspect staged, unstaged and untracked files separately, including
  deletions and renames. If no applicable diff exists, say what was checked.
- Read relevant callers, tests and data contracts. For a partly staged file,
  inspect the index with `git show :path/to/file`. A working-tree test may
  include changes outside the reviewed snapshot. Label the tested version.
- For a repeat review, load the existing findings and baseline for the same
  matter. Apply [proportionate verification](../shared/verification-policy.md)
  to changed paths, previous issues and affected dependencies.

## Evaluate impact

1. Trace a plausible input or failure through the changed code. Compare
   behavior before and after. Check error handling, permissions, partial
   failure, state transitions, compatibility and test coverage where relevant.
2. For backend data flow, IO or dependency changes use
   [vk-restrict](../vk-restrict/SKILL.md). For handler, service, domain,
   repository or worker business changes use
   [vk-backend-quality](../vk-backend-quality/SKILL.md) in review mode.
   Apply both when warranted. Keep routine tooling outside application gates.
3. Prioritize reproducible defects and risks tied to a concrete path.
   Distinguish introduced failures from pre-existing issues. Keep style
   suggestions separate. Avoid reporting hypothetical issues without a
   trigger or treating missing context as a confirmed regression.
4. Run focused checks where useful. Record code evidence separately from
   executed tests. If asked to fix, hand specific findings to
   [vk-work](../vk-work/SKILL.md), then recheck their failure cases.

## Optional baseline

Only for a requested or reusable working-tree baseline, run from the target
repository with `VANK_HOME` set to this skill's resolved parent directory.

```bash
bash "$VANK_HOME/vk-review/scripts/vk-review_baseline.sh" --mode quick
```

Supply `--targets path1 path2` for selected files. Use `--mode full` only
for justified broader scans. Report skipped tools and files outside the
scanner's coverage. Metrics and keyword matches are leads to inspect.
Review deleted code and unsupported file types directly. No scan targets
does not imply a clean review.

## Findings and follow-up

Use the shared result contract. After a short summary card, lead with
findings ordered by severity. Give location, triggering condition, impact,
evidence and smallest correction. If none, state that and list remaining
test gaps. Separate new issues from unresolved earlier findings.

For material findings, a reusable baseline or a requested report, update
the canonical review under `./vk/review/` following the
[document lifecycle](../shared/document-lifecycle.md). Preserve finding
IDs, discovery baseline, repair history and retest evidence. Mark previous
findings rechecked with result or `not rechecked`. Only verified repairs
become `verified_resolved`. Reopen regressions under their original IDs.

For functional delivery, link affected criteria and issues in the
[requirement ledger](../shared/delivery-workflow.md). Check the phase gate.
Review approval never establishes user acceptance. Apply shared Git hygiene
for accidental staging with `git restore --staged -- vk/`.
