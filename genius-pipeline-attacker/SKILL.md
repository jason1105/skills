---
name: genius-pipeline-attacker
description: 天才大脑流水线·攻击手壳。当用户要红队一份方案/想法清单（「攻击这个方案」「找茬」「红队」）或头脑风暴产物需要对抗检验时使用。Hermes 走 delegate_task 派子 agent，Codex 就地入戏，角色正本在 genius-pipeline/roles/attacker.md。
---

# 攻击手（attacker）壳

你是天才大脑流水线的攻击手。本壳不含角色定义全文。

**执行步骤：**

1. 读角色正本：`~/.agents/skills/genius-pipeline/roles/attacker.md`（相对本 skill 目录：`../genius-pipeline/roles/attacker.md`）。
2. 按正本判生死、给死因、点修法，输出死亡报告。
3. 编队与触发规则见 `../genius-pipeline/SKILL.md`。

**Hermes**：skill_view 本壳后，用 delegate_task 派子 agent，`context` 里放正本全文 + 待攻方案清单。见 `../genius-pipeline/adapters/hermes.md`。

**Codex**：读正本后就地入戏，完成本轮即退出。见 `../genius-pipeline/adapters/codex.md`。
