# jason1105/skills

个人跨 agent skills 主仓（Claude Code / Codex / Grok Build / Cursor / Hermes Agent / 其他经 `~/.agents/skills/` 共享位的 agent）。

本仓**同时是 `~/.agents/skills/` 的工作副本**：本机所有 agent 的全局 skill 都从这里发现；本地改完 `git diff` 直接可见差异，提交推送即分发（`npx skills add jason1105/skills`）。

## 自研 skill（本仓维护）

| 分类 | skill |
|---|---|
| PRD 工具链 | prd-source-baseline(基线三查) → prd-clarify(澄清关口 Q-xx/R-xx) → prd-parser → prd-detail-design → prd-interactive-prototype → prd-review（基准 rules/PRD编写规则.md） |
| 后端流水线 | backend-dev（父）+ backend-api/ddl/detailed-design/implementation/quality-gate/requirement-breakdown/verification/artifact-summary、markdown-lint（镜像备份：上游＝公司仓 devcenter/ai-code/skills，以本仓镜像为准时需回流公司仓） |
| 跨 agent 协作 | cross-agent-skill-ops、calling-hermes、calling-deepseek-harness、calling-opencode、calling-openhands |
| GitLab 接入 | check-gitlab、install-gitlab |
| 汇报与表达 | ste（ASD-STE100，同步自 dualface/ste-zh）、explaining-for-understanding |
| 文档与方法 | code-scan-report、update-skill、2red-product-whitepaper、web-learning-methodology、workflow-model-strategy、gitlab-mr-workflow |

## 外来 skill（上游安装，随本仓分发）

由各上游经 `npx skills add` 安装，本仓原样收编入库存档；升级用 `npx skills update <name>`，不手改。魔改过的应 fork 入本仓转自研。

| skill | 上游 |
|---|---|
| find-skills | vercel-labs/skills |
| last30days | mvanhorn/last30days-skill |
| majiayu000-backend-design-review | agentskill.sh/majiayu000/backend-design-review（不在锁文件，来源见 SKILL.md 头注记） |
| orca-cli | stablyai/orca |
| performance-optimization | addyosmani/agent-skills |
| product-monster-prd、product-monster-featurelist | poligy/kira-product-monster-skills（本地去掉 `2red-` 前缀改名；不在锁文件） |
| web-perf | cloudflare/skills |
| openspec、openspec-apply/archive-change、openspec-explore/propose/sync-specs | Fission-AI/OpenSpec |

## 约定

- 改自研 skill → 本仓 commit → push（远端 `jason1105/skills`，旧名 my-skills 同仓重定向）
- 外来 skill 升级后，commit 一次同步入库（`git status` 可见 diff）
- backend 套若在公司仓也有维护，改哪边哪边为准，同步时注明方向
- 历史删除件（如四角色流水线，2026-11-24 删）见 git log，废纸篓可恢复
