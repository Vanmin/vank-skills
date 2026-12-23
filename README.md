# Vank

Vank is a single installable package of software engineering skills. The root
[`SKILL.md`](SKILL.md) routes requests to the matching `vk-*` workflow.

- English: this file
- Chinese: [README.zh-CN.md](README.zh-CN.md)

## Layout

```text
vank/
  SKILL.md                 # router ($vank)
  shared/vk-core-contract.md
  vk-question/ ...         # child skills
  scripts/install.sh
  README.md
  README.zh-CN.md
```

Invoke a child like `$vk-work` directly or let `$vank` choose the workflow.

## Install

From this repository:

```bash
bash scripts/install.sh
```

That command:

1. Symlinks this repo to `~/.codex/skills/vank`, `~/.claude/skills/vank`, and `~/.cursor/skills/vank`.
2. Leaves children nested inside the bundle so hosts can discover them the same way they discover gstack skills.
3. Removes leftover host-root `vk-*` links to this repo, including links to retired skills.
4. Pins `vkpush` to `~/.local/bin/vkpush` when `vk-submit/scripts/vkpush` exists.

Dry run:

```bash
bash scripts/install.sh --dry-run
```

If a host does not recurse into nested `SKILL.md` files, `$vk-work` will be
missing and only `$vank` may show up. Re-run:

```bash
bash scripts/install.sh --with-shims
```

Uninstall links (does not delete this git repo):

```bash
bash scripts/uninstall.sh
```

Optional env vars: `CODEX_SKILLS_DIR`, `CLAUDE_SKILLS_DIR`, `CURSOR_SKILLS_DIR`, `AGENTS_SKILLS_DIR`, `LOCAL_BIN_DIR`.

Open a **new agent session** after install so the host reloads skills.

## Usage

| You say | What runs |
| --- | --- |
| `$vank` / "use vank" | Router picks a child, then follows that child's `SKILL.md` in full |
| `$vk-work`, `$vk-request`, … | Named child, skip the router |
| `/vk-review` in Claude Code | Same as `$vk-review` |

Do not treat the routing table as a substitute for a child skill.

Choose by the result you need. You can start at any step.

- `$vank Where is this request validated?` traces the code with `vk-read`.
- `$vank Fix the validation bug and add a regression test` goes to `vk-work`.
- `$vank Review the diff` runs `vk-review`. Committing and pushing each need authorization.

See [routing examples](references/routing.md) for overlapping requests.

### Previews and write scope

- `vk-gin-init` supports `--dry-run` to list additions and check conflicts without writing files or downloading modules.
- `vk-roadmap` updates a project `AGENTS.md` only when requested or required by the project.
- A written `vk-submit` rehearsal writes local reports under `vk/` and leaves the index and `.gitignore` unchanged. Exit 1 indicates a helper error, 2 an empty index and 3 blocked paths.
- Legacy migration lists candidates by default. After verifying the contents, select a single directory with `--apply vk-NAME`. See [local record rules](shared/vk-core-contract.md).

### Optional gstack delivery gates

`vk-work` remains the controller. After local verification it may read the
[Vank–gstack delivery bridge](references/gstack-bridge.md) only when a
specialist actually matches: browser QA for web UI, extra security review
when requested, or an authorized release. Backend capacity tests stay in
Vank. Ordinary commits stay in `vk-submit`. gstack `qa` must not commit.

### Children

| Skill | Use when |
| --- | --- |
| `vk-question` | Programming concepts and engineering trade-offs |
| `vk-read` | Read-only code tracing |
| `vk-roadmap` | Write a repository or module roadmap |
| `vk-request` | Turn requirements into a coding DSL, inline by default |
| `vk-restrict` | Backend data / IO / dependency gates |
| `vk-backend-quality` | Backend application business-layer implementation gate |
| `vk-gin-init` | Generate a Go/Gin skeleton with `GET /api/v1/greet` and optional storage templates |
| `vk-work` | Implement, repair, long-running delivery |
| `vk-review` | Diff review and risk |
| `vk-submit` | Commit, push, `vkpush` |
| `vk-ios-agents` | iOS multi-skill orchestration |
| `vk-skill-man` | Maintain the Vank package and its installation |

## Records

Only important skill records belong in the **target project**, not in this
package. Vank does not create a record merely because a skill ran:

- `./vk/<skill-key>/` (for example `vk-work` → `./vk/work/`)
- Long-running resume: one `./vk/work/checkpoint.md`, updated in place
- Ignore `vk/` in that project's `.gitignore`
- Record material decisions, risks, reusable plans, handoffs, blockers, and
  user-requested preservation. Skip routine Q&A, status checks, short reads,
  and trivial verified edits.
- Requested files such as a roadmap, DSL, or test report are direct deliverables,
  not extra execution records.
- Durable documents use stable matter IDs/paths, in-place revisions, and
  append-only change history. Delivery iterations are explicit; rerunning
  a skill does not create a new version. Existing project requirement files
  remain authoritative.
- Functional changes, completion, and acceptance must update the requirement
  and affected feature states. Completed pending acceptance and accepted are
  distinct. Review findings retain IDs, repair history, and verification
  status across runs. See [document lifecycle](shared/document-lifecycle.md).
- Functional delivery follows confirmation -> development -> testing ->
  acceptance -> completion. The canonical requirement links criteria to
  test runs, issues, repair/retest evidence, and acceptance attempts; failed
  work loops through repair/scope adjustment and reacceptance. The
  [delivery workflow](shared/delivery-workflow.md) includes a runnable phase
  checker. Submission does not imply acceptance or lifecycle completion.
- Verification is proportional: reuse valid evidence, check affected scope,
  and broaden only for a concrete risk. Default to two automatic repairs
  per same issue across sessions/tools, stopping earlier without progress.
  See [verification policy](shared/verification-policy.md).

Optional committed product context: `./vank/context|specs|decisions/`.
Do not duplicate live status there. See [references/contract.md](references/contract.md).

## Package maintenance

Day-to-day hygiene: `$vk-skill-man`. Shape and install policy: [references/governance.md](references/governance.md).
