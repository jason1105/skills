# PRD Skill 族

一套面向 AI agent 的产品需求文档（PRD）工作流 skill：从一份杂乱的需求素材出发，经澄清、详设、需求卡片与可交互原型，到合规评审，全程编号贯通、产物可双向溯源。

六个 skill 互相衔接，也可单独触发；跨 agent 可用（Claude Code / Codex / Cursor / Hermes / OpenCode 等——凡支持 `SKILL.md` 约定的运行时均可）。

## 安装

两种来源，装出来一样。

**从 GitHub（可更新）**

```bash
npx skills add jason1105/skills
```

交互式选择时只勾 `prd-*` 六个即可——仓里其余 skill 是维护者的其他工作流，与本族无关。装到全局（所有项目可用）加 `-g`。后续更新：

```bash
npx skills update
```

**从离线包（无网 / 一次性分享）**

解压 `prd-skills.zip` 后，在解压目录外执行：

```bash
npx skills add /path/to/prd-skills -y -a <你的agent>
```

`-a` 换成你的运行时（`claude-code` / `codex` / `cursor` / `hermes` / `opencode` …），多个 agent 用多个 `-a`；不加 `-a` 会交互式询问。离线包没有更新通道，新版以 GitHub 仓为准。

没有 `npx` 时，把六个 `prd-*` 目录直接拷进 agent 的 skills 目录（多数运行时是 `~/.agents/skills/` 或 `~/.claude/skills/`）即可——skill 只是目录 + `SKILL.md`，无需构建。

验证：在你的 agent 里说「评审一下这份 PRD」或「先澄清一下需求」，能触发对应 skill 即安装成功。

## 族全景

```
需求素材（冻结 docx / 评审回复 / 基线目录 / 口述）
  │
  ① prd-source-baseline ── 动笔前「三查」（仓有议题/MR 流程时）
  │     查在途 MR 是否改同一源件 / 源件归位 / 输出编号占号
  ▼
  ② prd-clarify ── 澄清关口
  │     七维扫描出问题清单 Q-xx → 用户拍板 → 裁决记录 R-xx
  ▼
  ③ prd-parser ── 杂源 → 结构化（可选，输入已规整时跳过）
  ▼
  ④ prd-detail-design ── 生成《{系统}_产品需求详细设计.md》
  │     文头 / 概述 / 功能模块章七段式 / 权限矩阵 / 非功能 / 附录六件
  ▼
  ⑤ prd-interactive-prototype ── 详设之后的两件产物
  │     《{系统}_需求卡片.md》 + 《{系统}_可交互原型.html》
  │     单文件断网可用 / 卡片抽屉 / 双向溯源 / 角色切换 / 故障注入
  ▼
  ⑥ prd-review ── 合规评审
        章节完整性 / 七段式 / 编号闭环 / 跨章一致性 / 验收覆盖 → 《-评审报告.md》
```

详设 + 卡片 + 原型合称「三件套」，同前缀同目录；加上澄清期的问题清单与裁决记录，一个需求周期共五份文件。

## 逐件说明

| skill | 触发场景 | 产物 | 关键约束 |
|---|---|---|---|
| `prd-source-baseline` | 仓有议题/MR 流程，即将按某需求稿动笔 | 三查报告 | 基线只钉已合并口径；输出编号先查在途 MR 占号 |
| `prd-clarify` | 素材到手、动笔之前 | `{系统}_澄清问题清单.md`、`{系统}_裁决记录.md` | 七维扫描；问题分阻塞/非阻塞；不代答、阻塞项未拍板不动笔 |
| `prd-parser` | 输入是 Word 一团乱 / 会议纪要 / 碎片文件 | 结构化基准文件 | 五类结构化内容先出对话、确认后落盘；无 GitLab 仓时基线目录流程可跳 |
| `prd-detail-design` | 「出需求详细设计 / PRD 详设」 | `{系统}_产品需求详细设计.md` | 功能点七段式；`REQ-{需求号}-xxx` 全期唯一；预留型需求降维不编造页面 |
| `prd-interactive-prototype` | 「出可交互原型 / 需求卡片 / 评审材料」，或详设已完成 | 需求卡片 MD + 单文件 HTML 原型 | 卡片四段式；原型双向溯源（卡片 ▶ 定位、徽标 ▶ 回卡片）；页面/非页面二分，非页面功能用独立紫色示意且不进主导航；`lint-prototype.py` 全绿才交付 |
| `prd-review` | 「评审 PRD / 需求评审 / PRD 自检」 | `<原文件名>-评审报告.md` | 双层基准（详设骨架 + `rules/PRD编写规则.md`）；跨章一致性六项；结论三档 |

## 常用说法 → 实际链路

| 你说 | agent 会跑 |
|---|---|
| 「根据 XX 需求稿出三件套」 | ①（有仓时）→ ② → ④ → ⑤ |
| 「先澄清一下这份需求」 | 单跑 ②，产出问题清单等你拍板 |
| 「出需求详细设计」 | ①（有仓时）→ ② → ④ |
| 「按这份详设出可交互原型和需求卡片」 | 单跑 ⑤ |
| 「评审一下这份详细设计」/「PRD 自检」 | 单跑 ⑥ |
| 「按 XX 提案 vN 调整三件套」 | ④⑤ 迭代模式（定位文件 → 读全量 → 吸收新裁决 → 同步改三件） |

## 编号体系（全链贯通）

| 体系 | 格式 | 用途 | 例 |
|---|---|---|---|
| 需求 | `REQ-{需求号}-xxx` | 功能唯一编号，详设/卡片/原型/评审六处闭环 | REQ-47589-01 |
| 验收 | `REQ-xxx-ACn` | GIVEN/WHEN/THEN 条款 | REQ-47589-01-AC2 |
| 异常 | `E-REQ-xxx-n` | 异常与提示文案 | E-REQ-001-1 |
| 澄清问题 | `Q-xx` | 澄清清单条目 | Q-01 |
| 裁决 | `R-xx` | 拍板记录，详设置信度引用 | R-03 |

需求号可来自禅道等外部体系，无外部号时用系统代称或日期。编号全期唯一、不复用；作废需求保留编号并标注作废。

## 写作规范

`prd-review/rules/PRD编写规则.md` 是 PRD 写作的唯一现行规范（强制清单版），`prd-review` 据此评审，`prd-detail-design` 据此成文。可单独阅读，作为人工写 PRD 时的对照清单。

## 适配自己的团队

- **编号来源**：`REQ-{需求号}` 的需求号若来自你自己的 issue 体系，在触发 prd-parser / prd-detail-design 时告知 agent 即可，格式约定不变
- **评审规则**：改 `prd-review/rules/PRD编写规则.md` 即同时影响评审与成文两处
- **原型主题**：`prd-interactive-prototype/assets/themes/` 下新增 `<name>.css` 即可扩展样式；`default.css` 文件头列出了全部 token 与类名约定
- **原型开关**：`with_ac`（验收内容，默认关）、`with_np`（非页面功能示意，默认开）、`theme`（样式主题，默认 `default`）

## 目录

```
prd-parser/                     杂源 → 结构化基准
prd-clarify/                    澄清关口
prd-source-baseline/            基线三查
prd-detail-design/              详设生成（references/ 骨架与七段式定义）
prd-interactive-prototype/      需求卡片 + 可交互原型（assets/themes/ 主题、scripts/ lint、references/ 运维笔记）
prd-review/                     合规评审（rules/PRD编写规则.md 写作规范）
```

## 修订记录

| 版本 | 日期 | 变更人 | 变更说明 |
|---|---|---|---|
| v0.1 | 2026-12-03 | lvwei | 首稿：族全景、逐件说明、链路、编号体系、适配说明 |
| v0.2 | 2026-12-03 | lvwei | 安装节加离线包与免 CLI 两种方式；配套手册随包 docs/ |
