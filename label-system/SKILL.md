---
name: label-system
description: data-report 项目级标签体系（GitLab CE 13.11 实测约束下的普通 label 方案）。建议题/建 MR 时选类别+状态+场景 label、校验互斥、处理来源标签。当要给 data-report 建 issue/MR 贴标、或标签相关规则有疑问时使用。
---

# data-report 标签体系（项目级）

GitLab CE 13.11 无 scoped label（EE 功能，实测 `::` 互斥不生效），用普通 label + 脚本互斥兑底。能力判定步骤见 `gitlab-mr-workflow` 的 `references/label-capability-probe.md`。

## 三组标签

**类别组（7 个，一单必贴一个）**——issue 与 MR 都贴：

| label | 含义 |
|---|---|
| 需求 | 有明确交付物的功能诉求 |
| 缺陷 | 行为与预期不符，含生产故障 |
| 技术债 | 内部质量项，不改对外行为 |
| 配置 | 部署/环境/密钥类变更 |
| 测试对齐 | 测试与实现同步更新 |
| 调查结论 | 无交付物的调研/评估记录 |
| 复核 | 对既有产出的核验 |

**状态组（2 个，issue 专属，二选一或不贴）**：

| label | 含义 |
|---|---|
| 待拍板 | 方案有分叉，等决策者选定 |
| 待确认 | 性质或归属未定 |

**场景组（2 个，issue 专属，任选可与状态共存）**：

| label | 含义 |
|---|---|
| 生产 | 生产环境故障关联 |
| 联调 | 外部联调关联 |

（拍板：生产/联调按场景而非互斥状态处理——可与待确认/待拍板共存。）

## 建单流程（替代旧标题前缀）

1. 标题只写摘要（如 `REQ-012 使用已订阅资源参与 Agent 调用`），**不写 `[类别][状态]` 方括号**——但issue/MR 标题也别套 Conventional Commits：CC type 是变更语义，7 类只有 5 类能映射（调查结论/复核无对应 type），状态/场景更是无处理——类别归 label，标题保持纯摘要。裸文本引用（群聊/离线）看不出类别属已知代价，痛了再议加回，先删后加成本高。
2. API 建单/建 MR 时 `labels=类别[,状态][,场景]` 一次带上：
   `glab api projects/7940/issues -X POST -f title=... -f description=... -f labels=需求,待拍板`
3. MR 标题维持 Conventional Commits `type(scope): 摘要`（不变），额外贴类别 label
4. 跑互斥校验（见 scripts/labels-lint.py）

## 互斥规则（脚本兜底）

- 类别组：恰好 1 个（缺=漏分类，多=语义混）
- 状态组：0 或 1 个（待拍板/待确认互斥）
- 场景组：0~2 个（生产+联调可同时贴，如现场故障引发的联调问题）
- 来源标签（`review-YYYY-MM-DD` 族）：不在三组内，不参与互斥；仅贴 issue、不贴 MR；一轮评审一张，用于 `?labels=review-2026-12-09` 找齐本轮任务

## 来源标签（评审/会议纪要映射）

- 命名：`review-YYYY-MM-DD`（review- 前缀 + 会议日期）；若未来来源多样化（周会/联调会），升级为 `src-review-*` / `src-meeting-*` 公共前缀
- 已决定→落实、待确认→调查/拍板、行动项→执行：三类纪要条目都必须有对应 GitLab issue；可复用已有 issue，多条纪要条目可共用一张
- 纪要条目编号写进 issue 正文（`来源: review-YYYY-MM-DD #N`），**不做双向链接**（拍板 D）——issue 侧不回链纪要 URL

## 废弃与保留

- `DEPRECATE_documentation`：挂牌后满月可删（改名会自动迁移历史关联，零断链风险）
- `milestone-plan` / `v1.1`：保留（milestone 语义在用）

## 推广到其他仓的流程

1. 先判目标仓 scoped label 能力（CE 无此能力，探针步骤见 `gitlab-mr-workflow` 的 `references/label-capability-probe.md`），再决定互斥兑底方式。
2. 项目级建标签（官方 Handbook 原则：尽量建在最低层级，拿不准建项目级，将来可升群组级）——描述三件套：何时贴/目的/DRI；同族用公共前缀；名字≤25字符防 UI 截断。
3. 废弃旧标签用 `DEPRECATE_` 前缀改名（不直接删——删除会抹历史关联断依赖；改名会自动迁移关联，挂牌满月后再删）。
4. 存量对齐：带前缀标题的换算贴标+标题瘦身；无前缀的按内容判类别贴标、标题不动；存量不追溯是原则，但量小（<10 条）时一次性对齐成本更低，拍板后执行。另拍板过两个坑：①`?labels=X` 过滤器前后返回不一致（先 1 条后 0 条），判定引用时用全量拉取+本地过滤交叉验证，别信单次过滤查询；②13.11 API 删不了 issue（DELETE 静默失败），测试单只能关不能删，探针类用完即关并标题标注 zz 前缀。
5. 改 `gitlab-mr-workflow` 的双轨说明，把新仓加入标签轨；GLOBAL-PROMPT §4 口径不变（已统一为「标签优先，前缀兤底」）。

## 存量处置（已完成）

存量 open issue 已对齐：带前缀的贴标+标题瘦身；无前缀的按内容判类别贴标、标题不动。存量标题不追溯。

## 互斥校验脚本

`python3 scripts/labels-lint.py`：输入 issue/MR 的 labels 集合，校验三组规则；建单流程末步必跑。用法见脚本头注释。
