---
name: vk-roadmap
description: Create or update a technical roadmap for a repository or module. Map responsibilities, feature flows, dependencies and staged engineering work. Use vk-read for inline code explanations.
---

# Repository roadmap

Load [the shared contract](../shared/vk-core-contract.md). Resolve the target
directory, project root and planning goal. For a subdirectory, inspect that
tree and its direct dependencies. Keep product code unchanged.

## Build the map

1. Identify entry points, configuration and module boundaries from manifests,
   project instructions, tests and code. Exclude generated files, vendor
   directories, build output and caches unless needed for the question.
2. Trace representative features from entry to state changes or output.
   Cite files and symbols for module ownership, cross-module calls and
   dependencies. Label unverified assumptions.
3. Separate observed architecture from proposed work. Prioritize concrete
   gaps by impact and dependency order. For each stage, name the affected
   modules, prerequisites, expected change and how to verify it. Respect
   the user's requested ordering and scope.

## Save and optionally sync

Reuse the roadmap for the same scope and goal under `./vk/roadmap/`. Use
`roadmap-<scope-slug>.md` for a new document. Follow the
[document lifecycle](../shared/document-lifecycle.md) for revision, baseline
and history. Keep the opening summary concise. Leave read-only requests
inline and avoid Git changes. For accidentally staged local records follow
the shared rule for `git restore --staged -- vk/`.

Sync a summary to an existing `AGENTS.md` only when requested or required
by the target project. From the target repository run:

```bash
python3 "$VANK_HOME/vk-roadmap/scripts/sync_roadmap_to_agents.py" \
  --target-dir "$TARGET_DIR" --roadmap-file "$ROADMAP_FILE"
```

The script searches upward through the repository root and updates only
the nearest file's `vk-roadmap` block. Outside Git it checks the target
directory alone. If absent, keep the roadmap and report that sync was
skipped. For ambiguous markers, inspect the file before any repair.

Use the shared result contract with a summary card. Report the target,
roadmap path, key findings, outstanding questions and whether sync ran.
