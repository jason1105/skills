---
name: genius-pipeline
description: 天才大脑流水线的协议正本：四个角色（problem-refiner 问题重构、result-judge 判卷、attacker 攻击、brainstorm-partner 头脑风暴）的定义、编队方式与触发规则。当用户提到「天才大脑」「流水线」「重构问题后执行」「判卷」，或要为 CC/OpenCode 初始化四个角色时使用。
---

# 天才大脑流水线

非琐碎任务的质量闸门：先把问题重构清楚、经用户确认基准，再执行，再判卷。方案类任务另有一条发散-对抗支线。

## 编队（两条线）

**主线（执行质量）**：problem-refiner → 用户确认基准 → 执行者 → result-judge
- refiner 产出的「真实目的 + 隐含假设」经用户确认后即判卷基准。
- judge 判不过 → 返工，最多 2 次；两次不过停下报告，建议回 refiner 重查。

**支线（方案发散）**：brainstorm-partner → attacker → 用户拍板
- storm 产出方案清单并在报告末尾推荐 2~3 个送攻。
- attacker 出死亡报告；存活方案回 problem-refiner 深挖后进执行。

## 触发规则

- **默认不自动跑，须用户点头**（说「跑流水线」「重构一下再干」「判卷」等）。
- 适用：产出会被用户拿去的方案/代码/文档。
- 不适用：琐碎问答、闲聊、纯信息查询。
- 全局约束见 `GLOBAL-PROMPT.md` §6（本仓根目录）。

## 四个角色

| 角色 | 职责 | 档位 |
|---|---|---|
| problem-refiner | 挖真实目的、隐含假设、最该反问的三点 | 强 |
| result-judge | 只判过/不过 + 一句话理由 | 中 |
| attacker | 判生死（活/死/重伤）+ 死因 + 重伤修法 | 中 |
| brainstorm-partner | 六阶段发散-收敛，产出可执行方案 | 强 |

角色提示词正本：`roles/<role>.md`（本 skill 目录下）。改角色只改正本；各 adapter 落地时引用正本内容，不另存副本。

## 各 agent 落地方式

| agent | 载体 | 初始化 |
|---|---|---|
| Claude Code | `~/.claude/agents/<role>.md` 原生 subagent | 首次触发时初始化（见 `adapters/claude-code.md`） |
| OpenCode | `~/.config/opencode/agent/<role>.md` subagent | 首次触发时初始化（见 `adapters/opencode.md`） |
| Hermes | 本仓 4 个壳 skill + delegate_task | `npx skills add` 装好即就绪（见 `adapters/hermes.md`） |
| Codex | 本仓 4 个壳 skill，就地入戏 | `npx skills add` 装好即就绪（见 `adapters/codex.md`） |

安装（一次装全）：`npx skills add jason1105/skills -g --skill 'genius-pipeline*'`

## 初始化检查（CC / OpenCode 首次触发时）

1. 识别当前 agent（CC / OpenCode / Hermes / Codex）。Hermes/Codex 用壳 skill，无需本流程。
2. 查标记 `~/.agents/skills/genius-pipeline/.state/<agent>.initialized`（内容 = roles/ 目录 hash）。
3. 未初始化 → 输出两条编号选项，等用户选：
   - `1. 自动初始化（推荐）—— 我现在生成文件，贴出内容/差异，你点头后落地`
   - `2. 手动初始化 —— 输出完整文件内容与路径，你自己保存`
4. 已初始化但 hash 与当前 roles/ 不符 → 提示「角色正本已更新，是否刷新 agents 文件」，等确认。
5. 已初始化且 hash 一致 → 跳过检查，直接进流水线。

写 `~/.claude/agents/`、`~/.config/opencode/agent/` 属于改 agent 全局配置：**落前贴 diff，用户点头后才写**。
