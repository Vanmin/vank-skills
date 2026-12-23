---
name: vk-skill-man
description: Audit, update or synchronize the Vank coding skill package, its shared engineering rules and installation links. Use for package maintenance and recurring vk skill checks.
---

# Maintain Vank

Load [the shared contract](../shared/vk-core-contract.md) and
[package governance](../references/governance.md). Work from the Vank
repository root for the commands below. Limit the audit to the requested
skill or package. Inspect additional installations when checking links or
when the user requests synchronization.

## Audit and improve

1. Check the Git baseline and inventory `vk-*/SKILL.md`. Compare directory
   names, frontmatter, UI prompts and the [router](../SKILL.md). Distinguish
   symlinks to one checkout from independent copies.
2. Check for broken references, overlapping triggers and mismatches between
   instructions and scripts. Reproduce failures before changing a workflow.
   Give explicit invocations more weight than listings in documentation.
   Lack of recent invocations alone is insufficient reason to delete a skill.
3. Run the package checks below. Fix issues within scope. For review-only
   requests report findings without applying changes.
4. Prefer one clear owner for each engineering task. Keep existing names and
   paths unless the task calls for a change. When retiring a skill, inspect
   its callers, remove its entry points and assets, update both READMEs, and
   check old installations for dangling links.
5. Verify the affected behavior in an isolated directory. For a routing
   change, try representative requests on both sides of the boundary.
   For a script change, check its success and failure paths.

## Package checks

```bash
python3 "${SKILL_CREATOR_DIR:-${CODEX_SKILLS_DIR:-$HOME/.codex/skills}/.system/skill-creator}/scripts/quick_validate.py" .
python3 vk-skill-man/scripts/auto_evolve_vk_skills.py --dry-run
bash scripts/install.sh --dry-run
```

The first command validates the router. The second validates children and
previews missing UI files. Run it without `--dry-run` to generate missing
files in scope. Correct existing UI files in place, preserving custom
prompts, policy and dependencies. Recheck flagged items after the fix.
For changes to routing, installation, sync or the pinned command, run
`python3 -B -m unittest discover -s vk-skill-man/tests`. The tests use
temporary installations and a fake Git command.

## Installation and sync

Bundle links reflect source edits directly. Reinstall only for link changes.
For independent copies, preview before applying:

```bash
python3 vk-skill-man/scripts/sync_vk_skills.py --dry-run --roots . /path/to/other/skills
```

Put the source bundle first. It defines the active children. For each child
and the shared directory, the newest tree by modification time wins in
either direction. Inspect differing copies before applying. Omit `--dry-run`
only for an authorized sync. Use `--prune` only for explicit file removal.
It does not uninstall retired skills from independent copies.

## Evidence and results

Follow the shared result contract. Start with a summary card, then report
the scope, material changes or findings, verification and unresolved risks.
Keep a clean check inline.

For changes, defects or reusable lessons, append a concise run to
`./vk/skill-man/skill-maintenance-YYYY-MM-DD.md` in the target project.
Record the baseline, counts before and after, changes, verification,
remaining issues and any repeatable prevention. Include the absolute log
path in the result. Keep local records ignored with `vk/`. For accidentally
staged records use `git restore --staged -- vk/`.
