# OpenCode 适配

## 载体

OpenCode subagent：`~/.config/opencode/agent/<role>.md`，frontmatter 带 `mode: subagent`、`model`、`permission`。OpenCode 主循环按 `description` 自动路由委派（`task` 工具），用户也可用触发词显式调用。

格式参照本机既有 `report-*.md` 系列 agent。

## 初始化产物

四个角色各一份：

```markdown
---
description: <roles/<role>.md 的 description 原文>
mode: subagent
model: <见下表>
permission:
  task: deny
  question: deny
  edit: deny
  bash: allow
---
<roles/<role>.md 正文原文>
```

四个角色都是只读分析类（不改代码、不派生 agent、不直接问用户），permission 统一按上表；`bash: allow` 供验证类命令（grep/读文件）使用。

| role | model |
|---|---|
| problem-refiner | 强档（重构需深度，按本机 opencode 配置里的最强模型） |
| result-judge | 中档 |
| attacker | 中档 |
| brainstorm-partner | 强档 |

model 字段写本机 OpenCode 配置里实际可用的模型名（如 `opencode-go/<model>`）。初始化时先读 `~/.config/opencode/opencode.json` 确认可用模型，不强猜。

## 初始化检测

- 状态文件：`~/.agents/skills/genius-pipeline/.state/opencode.initialized`，内容为 roles/ 目录的 hash。
- 检查 `~/.config/opencode/agent/` 下四个 `<role>.md` 是否齐全。
- 逻辑同 CC 适配：不存在 → 未初始化；hash 不符 → 提示刷新；一致 → 跳过。

## 自动初始化动作

1. 读 roles/ 正本 + 本文件映射 + 本机可用模型
2. 贴出四份文件完整内容与目标路径，用户点头
3. 写入 `~/.config/opencode/agent/`
4. 写状态文件
5. 提醒：OpenCode 重载配置后生效

## 手动初始化

输出四份文件完整内容与目标路径，用户自行保存。确认后只写状态文件。
