# Vank

Vank 是一套面向软件开发的技能包。一次安装后，根目录的 [`SKILL.md`](SKILL.md) 根据任务选择对应的 `vk-*` 子技能。

- 中文：本文件
- English: [README.md](README.md)

## 目录结构

```text
vank/
  SKILL.md                 # 路由器（$vank）
  shared/vk-core-contract.md
  vk-question/ ...         # 子技能
  scripts/install.sh
  README.md
  README.zh-CN.md
```

可以直接调用 `$vk-work` 等子技能，也可以让 `$vank` 根据任务选择。

说明文档与技能正文使用英文。面向用户的自然语言结果默认跟随用户语言。

## 安装

在本仓库根目录执行：

```bash
bash scripts/install.sh
```

该命令会：

1. 把本仓库软链到 `~/.codex/skills/vank`、`~/.claude/skills/vank`、`~/.cursor/skills/vank`
2. 让子技能留在包内，由宿主像发现 gstack 那样递归发现
3. 清理宿主根目录中指向本仓库的 `vk-*` 旧链接，包括已移除技能的失效链接
4. 若存在 `vk-submit/scripts/vkpush`，则固定到 `~/.local/bin/vkpush`

演练：

```bash
bash scripts/install.sh --dry-run
```

若宿主不会递归扫描嵌套 `SKILL.md`，安装后可能只看得到 `$vank`、看不到 `$vk-work`。请再跑：

```bash
bash scripts/install.sh --with-shims
```

卸载软链（不删除本 git 仓库）：

```bash
bash scripts/uninstall.sh
```

可选环境变量：`CODEX_SKILLS_DIR`、`CLAUDE_SKILLS_DIR`、`CURSOR_SKILLS_DIR`、`AGENTS_SKILLS_DIR`、`LOCAL_BIN_DIR`。

安装后请 **新开一个会话**，宿主才会重新加载技能。

## 用法

| 你怎么说 | 实际跑什么 |
| --- | --- |
| `$vank` / 「用 vank」 | 路由器选一个子技能，然后完整执行该子技能的 `SKILL.md` |
| `$vk-work`、`$vk-request` … | 直接进命名子技能，跳过路由 |
| Claude Code 里的 `/vk-review` | 等同 `$vk-review` |

不要用路由表顶替子技能正文。

按目标选择入口，已经完成的阶段可以跳过。

- `$vank 这个请求在哪里做参数校验？` 由 `vk-read` 追踪代码。
- `$vank 修复参数校验并补回归测试` 由 `vk-work` 实现并验证。
- `$vank 审查一下这次改动` 由 `vk-review` 检查差异。提交和推送分别需要授权。

多种任务组合时，参见[路由示例](references/routing.md)。

### 预演和写入范围

- `vk-gin-init` 的 `--dry-run` 检查文件冲突并列出新增文件，不写文件或下载依赖。
- `vk-roadmap` 默认只生成路线图。用户要求或项目明确规定时，才同步仓库内的 `AGENTS.md`。
- `vk-submit` 的书面预演只写入 `vk/` 下的本地报告，保留暂存区和 `.gitignore`。退出码 1 表示执行错误，2 表示没有暂存内容，3 表示提交范围检查未通过。
- 旧记录迁移默认只列出候选目录。核实内容后用 `--apply vk-名称` 指定单个目录。详见[本地记录规则](shared/vk-core-contract.md)。

### 可选的 gstack 交付门禁

`vk-work` 仍是总控。本地验证之后，仅当专项能力真正匹配时才读
[Vank–gstack 交付桥接规则](references/gstack-bridge.md)：有页面时的浏览器验收、用户要求的额外安全审查、或已授权的发布。后端容量测试留在 Vank。日常提交只走 `vk-submit`。gstack `qa` 不得提交。

### 子技能

| 技能 | 适用 |
| --- | --- |
| `vk-question` | 编程概念与工程方案取舍 |
| `vk-read` | 只读追踪代码 |
| `vk-roadmap` | 编写仓库或模块的技术路线图 |
| `vk-request` | 把开发需求整理成可执行 DSL，默认在对话中返回 |
| `vk-restrict` | 后端数据流 / IO / 依赖门禁 |
| `vk-backend-quality` | 后端应用业务层实施门禁 |
| `vk-gin-init` | 快速生成 Go/Gin 项目骨架、`GET /api/v1/greet` 示例和所选数据库模板 |
| `vk-work` | 实现、修复、长任务交付 |
| `vk-review` | diff 审查与风险 |
| `vk-submit` | 提交、推送、`vkpush` |
| `vk-ios-agents` | iOS 多技能编排 |
| `vk-skill-man` | 维护 Vank 技能包及其安装链接 |

## 本地记录

只有重要的技能执行记录才写在 **目标项目** 里，不写进本包；Vank 不会因为技能运行过就自动建档：

- `./vk/<skill-key>/`（例如 `vk-work` → `./vk/work/`）
- 长任务恢复：只维护一份 `./vk/work/checkpoint.md`，就地更新
- 目标项目 `.gitignore` 忽略 `vk/`
- 记录跨模块决策、风险、可复用方案、交接、阻塞和用户明确要求保留的内容；普通问答、状态确认、短暂阅读和已验证的小改动默认不记录。
- 路线图、DSL、测试报告等用户直接要求的文件仍会照常生成，它们不是额外的执行记录。
- 同一事项使用固定编号与文档路径，在原文档上更新当前内容、修订号和变更历史；需求迭代明确编号及关联，重复调用技能不会自动产生新版本。已有项目需求文档继续作为正式来源。
- 功能调整、开发完成、验收都必须回写需求正文、功能状态和历史。开发完成待验收与已验收分开；Review 问题保留固定编号、修复记录及复验状态。规则见 [文档生命周期](shared/document-lifecycle.md)。
- 功能交付遵循「需求确认 → 开发 → 测试 → 验收 → 完成」。同一需求文档关联验收标准、测试记录、问题、修复复测和验收结果；任一阶段失败，都回到记录、修复或调整需求、复测、再验收。[交付流程](shared/delivery-workflow.md)提供阶段检查脚本，缺少必要测试、仍有阻塞问题或未通过验收时不能标记完成；提交推送与验收状态分开。
- 复核按变化和风险决定：复用有效证据、定向检查受影响范围，确有新风险才扩大。相同问题默认最多自动修复两轮，无进展提前停止；换技能、工具或会话不重置次数，不因阶段切换或提交而重复完整复核。见[验证策略](shared/verification-policy.md)。

可选、可提交的产品上下文：`./vank/context|specs|decisions/`。不要在那里再写一份「当前状态」。见 [references/contract.md](references/contract.md)。

## 本包维护

日常卫生：`$vk-skill-man`。形态与安装策略：[references/governance.md](references/governance.md)。
