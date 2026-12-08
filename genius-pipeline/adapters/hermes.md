# Hermes 适配

## 载体

本仓的 4 个壳 skill：`genius-pipeline-refiner/`、`genius-pipeline-judge/`、`genius-pipeline-attacker/`、`genius-pipeline-storm/`。Hermes 装上即就绪，无需初始化。

## 工作方式

主循环 skill_view 加载壳后，用 `delegate_task` 把角色下放给子 agent：

- `goal`：任务描述 + 本文件的编队规则摘要。
- `context`：必含 `genius-pipeline/roles/<role>.md` 的完整正文（子 agent 看不到本仓，必须把正本全文塞进 context）。
- 档位：refiner/storm 用强模型，judge/attacker 用中档（参照 skill `workflow-model-strategy`）；模型由主会话配置决定，壳不指定。

## 壳的分工

| 壳 | 对应角色 | 典型触发词 |
|---|---|---|
| genius-pipeline-refiner | problem-refiner | 「重构一下这个问题」「先挖假设」 |
| genius-pipeline-judge | result-judge | 「判卷」「这个结果过关吗」 |
| genius-pipeline-attacker | attacker | 「攻击这个方案」「找茬」 |
| genius-pipeline-storm | brainstorm-partner | 「头脑风暴」「想几个方案」 |

主循环也可以直接 skill_view 加载 `genius-pipeline` 本 skill 拿编队规则，不必经过壳。

## 与 superpowers:brainstorming 的边界

Hermes 已有 superpowers `brainstorming` skill。冲突时以触发词判断：「头脑风暴」若指向明确任务方案生成，用 `genius-pipeline-storm`；探索性想法漫游（无明确交付物）用 `superpowers:brainstorming`。
