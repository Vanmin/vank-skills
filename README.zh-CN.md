# Vank

Vank 是一套 gstack 式 skill 包：**一个 git 仓库、一次安装、多个子技能**。

根目录 [`SKILL.md`](SKILL.md) 只做路由。真正的工作流在嵌套的 `vk-*` 目录里（问答、读代码、roadmap、需求 DSL、后端门禁、实现、评审、提交、写作、iOS、流程图、飞书、技能治理）。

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

子技能的 `name:` 仍是 `vk-*`，所以 `$vk-work` 继续有效。`$vank` 只负责路由；`$vk-work` 才执行。

说明文档与技能正文使用英文。面向用户的自然语言结果默认跟随用户语言。

## 安装

在本仓库根目录执行：

```bash
bash scripts/install.sh
```

该命令会：

1. 把本仓库软链到 `~/.codex/skills/vank`、`~/.claude/skills/vank`、`~/.cursor/skills/vank`
2. 让子技能留在包内，由宿主像发现 gstack 那样递归发现
3. 清掉宿主根上指向本仓库的散装 `vk-*` 链接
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

常见顺序（已完成的阶段直接跳过）：

```text
question / read / roadmap → request → restrict → work → review → submit
```

专项技能（`vk-writer`、`vk-ios-agents`、`vk-diagram-guard`、`vk-write-lark`）只在对应领域出现时加载。

### 可选的 gstack 交付门禁

`vk-work` 仍是总控。本地验证之后，仅当专项能力真正匹配时才读
[Vank–gstack 交付桥接规则](references/gstack-bridge.md)：有页面时的浏览器验收、用户要求的额外安全审查、或已授权的发布。后端容量测试留在 Vank。日常提交只走 `vk-submit`。gstack `qa` 不得提交。

### 子技能

| 技能 | 适用 |
| --- | --- |
| `vk-question` | 概念、取舍、问答 |
| `vk-read` | 只读追踪代码 |
| `vk-roadmap` | 仓库 / 模块地图 |
| `vk-request` | 意图 → 可执行 DSL |
| `vk-restrict` | 后端数据流 / IO / 依赖门禁 |
| `vk-backend-quality` | 后端应用业务层实施门禁 |
| `vk-gin-init` | 快速生成 Go/Gin 项目骨架、`GET /api/v1/greet` 示例和所选数据库模板 |
| `vk-work` | 实现、修复、长任务交付 |
| `vk-review` | diff 审查与风险 |
| `vk-submit` | 提交、推送、`vkpush` |
| `vk-writer` | 长文成套资产 |
| `vk-ios-agents` | iOS 多技能编排 |
| `vk-diagram-guard` | 流程图门禁与修复 |
| `vk-write-lark` | 本地文档 → 飞书计划（有工具且目标明确才真写） |
| `vk-skill-man` | 维护本包 / 本地 skill 卫生 |

## 本地记录

只有重要的技能执行记录才写在 **目标项目** 里，不写进本包；Vank 不会因为技能运行过就自动建档：

- `./vk/<skill-key>/`（例如 `vk-work` → `./vk/work/`）
- 长任务恢复：只维护一份 `./vk/work/checkpoint.md`，就地更新
- 目标项目 `.gitignore` 忽略 `vk/`
- 记录跨模块决策、风险、可复用方案、交接、阻塞和用户明确要求保留的内容；普通问答、状态确认、短暂阅读和已验证的小改动默认不记录。
- roadmap、DSL、文章等用户直接要求的文件仍会照常生成，它们不是额外的执行记录。
- 同一事项使用固定编号与文档路径，在原文档上更新当前内容、修订号和变更历史；需求迭代明确编号及关联，重复调用技能不会自动产生新版本。已有项目需求文档继续作为正式来源。
- 功能调整、开发完成、验收都必须回写需求正文、功能状态和历史。开发完成待验收与已验收分开；Review 问题保留固定编号、修复记录及复验状态。规则见 [文档生命周期](shared/document-lifecycle.md)。
- 功能交付遵循「需求确认 → 开发 → 测试 → 验收 → 完成」。同一需求文档关联验收标准、测试记录、问题、修复复测和验收结果；任一阶段失败，都回到记录、修复或调整需求、复测、再验收。[交付流程](shared/delivery-workflow.md)提供阶段检查脚本，缺少必要测试、仍有阻塞问题或未通过验收时不能标记完成；提交推送与验收状态分开。
- 复核按变化和风险决定：复用有效证据、定向检查受影响范围，确有新风险才扩大。相同问题默认最多自动修复两轮，无进展提前停止；换技能、工具或会话不重置次数，不因阶段切换或提交而重复完整复核。见[验证策略](shared/verification-policy.md)。

可选、可提交的产品上下文：`./vank/context|specs|decisions/`。不要在那里再写一份「当前状态」。见 [references/contract.md](references/contract.md)。

## 本包维护

日常卫生：`$vk-skill-man`。形态与安装策略：[references/governance.md](references/governance.md)。
