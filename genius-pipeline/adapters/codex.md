# Codex 适配

## 载体

本仓的 4 个壳 skill（与 Hermes 共用）：`genius-pipeline-refiner/`、`genius-pipeline-judge/`、`genius-pipeline-attacker/`、`genius-pipeline-storm/`。装上即就绪，无需初始化。

## 工作方式

Codex 无原生 subagent 派生机制，壳被触发时**就地入戏**：读 `genius-pipeline/roles/<role>.md` 正本，按正本的角色、纪律、输出格式执行该轮工作，完成本轮后退出角色回到默认模式。不自建 `~/.codex/` 下的角色文件。

## 就地入戏的边界

- 一次只扮演一个角色，不自我对话（不左脑 refiner 右脑 judge）。
- judge 判卷轮必须在执行轮之后单独发起，基准用 refiner 轮经用户确认的文本，不自己编。
- 模型档位无法在会话内切换时，保持默认档位，在报告开头注明「本角色建议强/中档」。
