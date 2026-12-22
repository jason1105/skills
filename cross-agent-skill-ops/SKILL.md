---
name: cross-agent-skill-ops
version: "1.0.0"
author: lvwei
license: MIT
description: Use when 建跨 agent 共享 skill、误说 plugin、或 skill 找不到时。
metadata:
  hermes:
    tags: [skills, multi-agent, plugin, symlink]
    related_skills: [hermes-agent]
---

# 跨 agent skill 布局与维护

## When to Use

- 用户要求某 skill「适用于 cc/codex/grok/cursor」或「做成 plugin 提供多个 skill」
- skill_manage 报 `Skill not found` 但此前见过它（正本已迁、软链断开）
- 同一 skill 需要在多个 agent 间保持单一代码源
- 做 skills 管理/迁移/分发方案（盘点归属、定哪些入仓）

## 盘点归属的取证方法（判断「自有 vs 外装」不能只看安装标记）

`.bd-meta.json`/skill-lock 类安装标记只证明「从某处安装过」，不证明「别人写的」。给 skill 定归属（迁个人仓/留安装层/归公司仓）时逐层取证：

1. **读 meta 的 path 字段**拿到源仓目录名，再 `mdfind -name <源仓名>` 或 `search_files(target='files')` 找本机源仓
2. **查源仓 git**：`git log --format='%an %ae'` 看作者是不是用户本人；`git log --all --oneline -- <skill>/` 查全历史（注意分支——skill 可能被挪到独立 feature 分支而非删除，`git branch -a` 全看）
3. **三目录存在性比对**（~/.agents / ~/.claude / 源仓）：先 `-d` 测存在性再 diff——不要对不存在的路径跑 `diff -rq | wc -l`，报错行被计数后「差异 0」会被误读成「两侧一致」（实踩：把「两边都没有」当成「内容相同」得出了错误归属结论）
4. **内容侧写**：grep SKILL.md 里的 github/gitlab/agentskill.sh 源链接、agent 工具名痕迹（`.Codex` vs `claude` 路径写法能暴露哪个 agent 的变体）、作者字段
5. **mtime 批次**：多个 skill 同一分钟 mtime ＝ 一次批量安装/迁移操作，可用来归批

典型判定：同一 skill 在公司仓有 commit 且作者是用户 ＝ 自研公司资产（上游真相源在公司仓，个人仓只做备份镜像）；公司仓全历史零 commit 且只存在于个人目录 ＝ 纯个人自研；SKILL.md 有第三方 repo 链接 ＝ 社区外装。同 skill 在 ~/.claude 与 ~/.agents 双份且差异仅为工具名适配（`~/.claude/skills/` ↔ `~/.Codex/skills/`）＝ 旧的「每 agent 一份拷贝」分发模式残留，收仓时统一为 open 标准写法（不硬编码 agent 专属路径）后废弃拷贝。

## skills 分发三层架构（用户已定）

源码层（开发+版本）→ 安装层（使用）→ 接入层（发现）。用户仓库：github.com/jason1105/skills，本地工作副本＝`~/.agents/skills`（安装与开发同位），结构 `<skill-name>/SKILL.md` 平铺。

- **核心原则：仓库是唯一真相源，安装目录是生成物**。自有 skill 一律在仓库改，`npx skills add <本地仓路径> -g --skill <name>` 本地装回实测，满意后 commit+push+tag；不手改 `~/.agents/skills/` 里的已安装副本（update 会覆盖，手改即造分叉）
- **`npx skills` CLI**（vercel-labs/skills）：`find` 找、`add owner/repo[@tag] [--skill n] [-a agent]` 装（会检测本机 agent 供勾选）、`list`/`check`/`update`/`remove` 管、`use` 试用不装；cc/codex/cursor/hermes-agent/grok 全在官方支持列表（Hermes 全局位就是 `~/.hermes/skills/`）
- **项目级 vs 全局**：团队 skill 放 `<project>/.agents/skills/`（随 git 分发不走 CLI）；个人的放全局。两条通道不混
- **内外双仓**：公司专属 skill（tsin/gzjy 系）只进内网 GitLab；个人通用 skill GitHub 为上游。「个人写、公司用」的 skill 可经用户明示豁免后以备份镜像身份进个人仓（标注公司仓为上游真相源）
- **分发阈值**：用过 2 次以上、version ≥1.0、无本机绝对路径硬编码才发布
- **外部 skill 的本地魔改会被 update 冲掉**——魔改过的 fork 成自有仓再装
- 详细方案文档：`blogs/Tools/skills 管理方案.md`（含迁移清单判定表）

## 核心事实（先核实再引用）

各 agent 的 plugin 机制互不互通：cc 走 plugin marketplace、codex 走 `[plugins."]` 配置、grok 是 bundled plugins——plugin 是**工具/hook 扩展**（如 ~/.hermes/plugins/ 下 plugin.yaml 那种），不是 skill 的打包形态。用户说「一个 plugin 提供两个 skill」时，落地等价物是**同一目录下的姊妹 skill**：装一次、两个能力、互相引用。skill 是唯一跨 cc/codex/grok/cursor/hermes 的复用载体。

skill 发现机制（实测）：grok 原生扫 `~/.agents/`、`~/.grok/`、`~/.claude/`、`~/.cursor/` 四目录；cc 读 `~/.claude/skills/`；codex 读 `~/.codex/skills/`；Hermes 读 `~/.hermes/skills/<category>/<name>/`（唯一带 category 子目录）。`~/.agents/skills/` 是跨 agent 共享标准位（open SKILL.md 格式各家通用）。

## 布局与维护流程（repo-first 新常态）

1. **正本＝仓库** `~/.agents/skills/<name>/`（平铺无 category；frontmatter 用 open 标准 name+description，Hermes 专属 metadata.hermes 等扩展字段无害保留）。仓库同时是安装目标，正本即装机件；改动一律走 worktree 分支 + PR 入库，合并后 ff 主仓（工作区有另一会话在途改动时 stash→ff→pop，冲突按在途侧与合并侧谁更新解决——在途侧基于旧版写的条款已被 PR 超越时取合并侧，stash 条目保留作回滚凭据）。
2. **改自有 skill**：仓库改 → `npx skills add ~/MyProjects/lvwei/ai/skills -g --skill <name>` 装回实测 → commit/push；机器间同步 `npx skills update -g`。
3. **跨 agent 分发**：`npx skills add <repo> -g` 勾选 agent。实测接入形态：cc/grok/hermes 得各自目录软链；**codex/cursor 走 ~/.agents 共享位、不建独立目录**——验证 cursor 别去 ls ~/.cursor/skills（空是正常），查 ~/.agents/skills/。仓库工作副本现为 `~/.agents/skills`（既是 clone 又是安装目标，本地改后 CLI 拉取内容一致不会造 diff）。
4. **仅本地临时接入**（不入仓）才手工软链：`ln -s ../../.agents/skills/<name> ~/.claude/skills/<name>`；Hermes 带 category 时 `ln -s ../../../.agents/skills/<name> ~/.hermes/skills/<category>/<name>`。
5. **skill 间引用写纯文本**——related_skills 元数据是 Hermes 专属，别依赖它传跨 agent 语义。
6. **skill_manage 管不到 CLI 装的软链 skill**（报 not found 但 skill_view 可读）：这是注册表边界不是 skill 丢失；直接改仓库正本再重装，别在 ~/.hermes 下重建造成双正本。


## 用词标准（写/改 skill 正文）

- **用简单词汇，不自造术语**（用户拍板）：分类与机制命名用字面自解释的词——「页面章/无页面章」而非「型谱」，「流程语义表」而非「管道级语义表」。一个词需要解释才能懂＝换词。
- **一族文件改名的收口验证**：概念改名波及正本/模板/清单多处时，grep 旧词全族清零、新词在各处命中一致才算完——同词不同译是族内分叉之源。

## Hermes category 语义与双挂模式（已验证）

- Hermes 按路径深度定 category：`category/name/SKILL.md` 三段取首段；顶层两段返回 None，呈现为 **general**。`npx skills` CLI 不认识 category 约定，一律装 `~/.hermes/skills/` 顶层＝general
- **双挂模式**：CLI 顶层挂载（skills_list/skill_view 按名解析）＋手工在 `~/.hermes/skills/<category>/<name>` 补软链指同一 `~/.agents` 正本（用户分类视图）。同目标 symlink 视图被 resolve_skill_catalog 标 shadowed、不告警，名字解析仍取一个——无害，是特性不是债
- **红线：清「双挂」勿删分类侧软链**。用户按 category 找 skill（productivity/ 下的 PRD 工具链），CLI 重装后顺手清掉 category 链＝用户视角「skill 消失」。去重判据：两条链指向**不同正本**才需处理；同目标双链保留

## 坑

- **rm 目录后立即 ln 可能没删干净**：Finder 占用等原因，软链会建进残留目录内部（目录里出现同名链）。ln 前 `readlink` 验证目标不存在，建完 `readlink` + `diff -q` 确认指向正本。
6. **skill_manage 的 not found ≠ skill 不存在**：它只管 active profile 的 skills 树（~/.hermes/skills），正本在 ~/.agents 且 Hermes 链未挂时报 not found——先 ls 软链，别重建 skill 造成双正本。
7. **合入仓 ≠ 已装机**：直接写进仓（PR 合并）的新 skill，各 agent 发现位没有软链、skill-lock 无条目——正本在但隐形。收尾时补 `npx skills add <repo> -g --skill <name>` 一次：建链（hermes/claude 得相对软链 `../../.agents/...`；codex/cursor 走 ~/.agents 共享位不建链是正常形态）+ 写锁（source=github、commit、skillFolderHash）。无锁条目时 `npx skills update` 不会碰它——本地直改正本不会被覆盖，但也不受统一更新管理。
8. **规则双源必同步**：同一条规则同时活在 GLOBAL-PROMPT（各 agent 全局提示词）和领域 skill（如议题标题规范同时在 GLOBAL-PROMPT §4 与 gitlab-mr-workflow）时，改一侧必查另一侧——只改 skill 会让全局提示词带着旧口径继续指挥建单。改完 GLOBAL-PROMPT 还要跑仓内 `scripts/sync-global-prompt.sh` 同步 SOUL.md/AGENTS.md（CC 的 CLAUDE.md 是 @ 引用无需同步）。
- **Hermes 系统技能树刷新有延迟**：新建/改链后当前会话的 skills_list 可能仍看不到，下个会话才出现；当前会话要用就直接读正本路径执行。
