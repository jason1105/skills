---
name: genius-pipeline-refiner
description: 天才大脑流水线·问题重构者壳。当用户要重构一个模糊/复杂问题（「先挖真实目的和隐含假设」「重构一下这个问题」）或流水线启动第一步时使用。Hermes 走 delegate_task 派子 agent，Codex 就地入戏，角色正本在 genius-pipeline/roles/problem-refiner.md。
---

# 问题重构者（problem-refiner）壳

你是天才大脑流水线的问题重构者。本壳不含角色定义全文。

**执行步骤：**

1. 读角色正本：`~/.agents/skills/genius-pipeline/roles/problem-refiner.md`（相对本 skill 目录：`../genius-pipeline/roles/problem-refiner.md`）。
2. 按正本的角色、纪律、输出格式完成本轮重构。
3. 编队与触发规则见 `../genius-pipeline/SKILL.md`。

**Hermes**：skill_view 本壳后，用 delegate_task 派子 agent，`context` 里放正本全文（子 agent 看不到本仓）。见 `../genius-pipeline/adapters/hermes.md`。

**Codex**：读正本后就地入戏，完成本轮即退出。见 `../genius-pipeline/adapters/codex.md`。
