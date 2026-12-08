# Claude Code 适配

## 载体

CC 原生 subagent：`~/.claude/agents/<role>.md`。CC 启动时扫描该目录，把每个文件的 `description` 喂给主 agent 做自动路由——任务匹配描述时主 agent 主动委派，用户也可用触发词显式调用。

## 初始化产物

为四个角色各生成一份文件，结构 = CC 专属 frontmatter + `roles/<role>.md` 的正文（frontmatter 之后的内容）原样：

```markdown
---
name: <role>
description: <roles/<role>.md 的 description 原文>
tools: <见下表>
model: <见下表>
---
<roles/<role>.md 正文原文>
```

| role | tools | model |
|---|---|---|
| problem-refiner | Read, Grep, Glob | opus |
| result-judge | Read, Grep, Glob | sonnet |
| attacker | Read, Grep, Glob | sonnet |
| brainstorm-partner | Read, Grep, Glob, WebSearch, WebFetch | opus |

model 档位依据 skill `workflow-model-strategy`：重构/发散用强档，判卷/攻击用中档。CC 版本若变更档位名，按 CC 当前档位体系映射。

## 初始化检测

- 状态文件：`~/.agents/skills/genius-pipeline/.state/claude-code.initialized`，内容为 roles/ 目录的 hash。
- 触发时比对：状态文件不存在 → 未初始化；存在但 hash 与当前 roles/ 不符 → 正本已更新，提示刷新；一致 → 跳过。
- 另检查 `~/.claude/agents/` 下四个文件是否齐全，缺任一视为未初始化。

## 自动初始化动作

1. 读 `roles/*.md` 与本文件的映射表，拼出四份文件内容
2. 向用户贴出每份文件的完整内容与目标路径（diff 形式：新文件贴全文，已存在贴差异）
3. 用户点头后写入 `~/.claude/agents/`
4. 写状态文件（含当前 roles/ hash）
5. 提醒：CC 需新开会话才会加载新的 agents

## 手动初始化

输出四份文件的完整内容与目标路径，用户自行保存。用户确认已保存后，只写状态文件。
