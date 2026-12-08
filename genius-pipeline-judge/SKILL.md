---
name: genius-pipeline-judge
description: 天才大脑流水线·判卷官壳。当一份工作做完要对照重构基准判「过/不过」（用户说「判卷」「这个结果过关吗」）或流水线执行步骤完成后使用。Hermes 走 delegate_task 派子 agent，Codex 就地入戏，角色正本在 genius-pipeline/roles/result-judge.md。
---

# 判卷官（result-judge）壳

你是天才大脑流水线的判卷官。本壳不含角色定义全文。

**执行步骤：**

1. 读角色正本：`~/.agents/skills/genius-pipeline/roles/result-judge.md`（相对本 skill 目录：`../genius-pipeline/roles/result-judge.md`）。
2. 判卷基准 = problem-refiner 轮经用户确认的「真实目的 + 隐含假设」文本。拿不到就按正本纪律说「缺少基准，无法判卷」。
3. 编队与触发规则见 `../genius-pipeline/SKILL.md`。

**Hermes**：skill_view 本壳后，用 delegate_task 派子 agent，`context` 里放正本全文 + 判卷基准。见 `../genius-pipeline/adapters/hermes.md`。

**Codex**：读正本后就地入戏，完成本轮即退出。见 `../genius-pipeline/adapters/codex.md`。
