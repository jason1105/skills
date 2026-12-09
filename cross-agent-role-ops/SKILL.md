---
name: cross-agent-role-ops
description: Use when 把提示词/角色/全局规则分发到多个 agent（CC/Codex/Hermes/OpenCode 等）、做全局提示词唯一源、或给角色类资产定「正本-壳-adapter」布局时。
---

# 跨 agent 分发角色/提示词（正本 + sync 脚本 + adapter）

## When to Use

- 要把一份提示词/行为规则/角色定义同时给多个 agent 用，不想每家维护一份拷贝
- 已有 `~/.claude/CLAUDE.md`、`~/.codex/AGENTS.md`、`~/.hermes/SOUL.md` 各自为政，要收敛成唯一源
- 把 agent 角色文件（如 CC 的 `~/.claude/agents/*.md`）做成可经 skills 仓分发的资产
- 用户报「同一规则在三家说法不一致」「改一处其他家没跟上」

## 核心结论（先核实过再引用）

1. **agent 全局提示词入口互不通用**：CC=`~/.claude/CLAUDE.md`、Hermes=`~/.hermes/SOUL.md`、Codex=`~/.codex/AGENTS.md`。`@path` 引用只有 CC 确证支持；SOUL.md/AGENTS.md 的 import 行为未确证 → 不能赌，用注入。
2. **skill 分发链只搬文本不执行脚本**：`npx skills add` 只下载+软链，不跑 postinstall、不执行任何 skill 内脚本（CLI 无钩子，vercel-labs/skills issue #1155 仍 open）。所以「装完即初始化」做不到，初始化只能靠 agent 读 skill 后自己生成文件。
3. **agent 无法在读 skill 时执行代码**，但可以读文本后**生成文件**——初始化动作定义为「输出文件内容+写盘」即可，不是真执行代码。

## 布局（一主四壳 + adapters）

```
<repo>/
  GLOBAL-PROMPT.md          # 全局规则唯一正本（§人设/安全铁律/工作方式/…）
  scripts/sync-global-prompt.sh  # 注入器（幂等+备份+--check）
  <pipeline>/               # 协议正本 skill
    SKILL.md                #   编队/触发/初始化检查流程
    roles/<role>.md         #   角色正本（通用化，去 agent 专属物）
    adapters/<agent>.md     #   每家一份落地方式
  <pipeline>-<role>/        # 路由壳（每个角色一个薄 skill）
    SKILL.md                #   只含触发词+指路读正本
```

## 四家分发通道（按载体能力分流）

| agent | 全局提示词 | 角色 | 初始化 |
|---|---|---|---|
| Claude Code | CLAUDE.md 一行 `@~/.agents/skills/GLOBAL-PROMPT.md` | `~/.claude/agents/<role>.md` 原生 subagent | 首次触发时生成（贴 diff 等点头） |
| Hermes | SOUL.md 标记块注入 | 壳 skill + delegate_task | `npx skills add` 即就绪 |
| Codex | AGENTS.md 标记块注入 | 壳 skill，就地入戏 | `npx skills add` 即就绪 |
| OpenCode | 无全局提示词位（未确证） | `~/.config/opencode/agent/<role>.md` subagent | 首次触发时生成（贴 diff 等点头） |

## 正本通用化规则（CC 专属物 → 通用写法）

正本里的角色定义必须去掉 agent 专属物，否则别家照抄会失效：

| CC 专属 | 通用化为 |
|---|---|
| `tools: Read, Grep, Glob, WebSearch` | 「读文件/搜索类工具」（能力描述） |
| `AskUserQuestion` 中途提问 | 「无法中途向用户提问」（独立上下文前提） |
| `memory: user` / agent memory | 「记忆机制（有则写，无则跳过）」 |
| `browser_evaluate` 等具体工具名 | 「浏览器评估类工具」 |
| `model: opus/sonnet` | 「强档/中档」（各家档位名不同） |

反向同理：adapter 落地时把通用能力描述**还原**成该家的具体工具名/档位名/权限块。

## sync 脚本要点（已实测的坑）

- **幂等**：标记块 `<!-- BEGIN -->…<!-- END -->` 圈住注入段，重跑先剥旧块再追加，内容不变则不写文件。
- **写入前备份** `.bak-<ts>`；`--check` 模式只比对不写，可挂 CI。
- **只动标记块**：目标文件的专属段（人设、agent 特有规则）永不被碰。
- **bash 全角括号坑**：中文全角括号紧贴变量名（`$CC_REF）`）会被 bash 并进变量名报 unbound——变量一律 `${VAR}` 花括号界定。echo 混排中文与变量统一用双引号整串。
- CC 通道不注入只**校验**：`grep` @ 引用行在不在，不在报缺（exit 1 提示手工加）。

## 初始化检查流程（CC/OpenCode 首次触发）

1. 识别当前 agent。
2. 查 `~/.agents/skills/<pipeline>/.state/<agent>.initialized`（内容=roles/ 目录 hash）。
3. 无 → 出两条编号选项：`1. 自动初始化（推荐，贴 diff 后落地）` / `2. 手动（输出全文自己贴）`。
4. hash 不符 → 提示「正本已更新，是否刷新」。
5. 一致 → 跳过直进。
- `.state/` 是本地生成物，进 `.gitignore`。
- **改 agent 全局配置目录（`~/.claude/agents/` 等）落前必须贴 diff 等用户点头**——写入可能被保护闸拦截，拦了不重试，转告用户手动贴。

## 验收清单

- [ ] 干跑 sync：写入/幂等（二跑报无变化）/`--check` exit 码/备份生成
- [ ] 注入段与正本 `diff` 逐字一致
- [ ] 目标文件专属段（人设/agent 专属规则）前后不变
- [ ] 壳 skill 的 `~/.agents/skills/<pipeline>/…` 相对路径在装后真实可达
- [ ] README 登记新条目；`.state/` 入 `.gitignore`
- [ ] 分支 + PR 入库，合并后本机跑一次 sync 收尾
