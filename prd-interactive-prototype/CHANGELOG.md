# CHANGELOG

- 2.4.0 — 非页面判定规则收紧（事故驱动：v0.0.5 原型 28 条 REQ 仅 3 条标 np，异步生成／SPI／DataProvider 契约／内置扫表调度等被画成真实页面普通卡片，「变更分级」「接入示意」进了主导航）：§1 新增**主判据 W1「生产环境客户看了有意义吗」**——先通读整篇详设定读者，再把每条 REQ 放回该角色工作流判「操作」还是「感受」，必须结合上下文、逐条孤立看必漏；W2-W5 降为辅助启发（命中回 W1 再判）；反向约束有业务入口的必须画真实页、一条 REQ 单载体。**判定留痕强制**：STORIES 新增必填 `npWhy`（全部 REQ，含真实页面写「客户操作入口：…」），卡片 MD 文头必须有「非页面判定表」全部 REQ 逐条列出（lint⑪ 对账两源集合相等）。**示意隔离**：`.np` 示意不进主导航 `<nav>`（lint⑫），不嵌入真实页面 section（lint⑬），只允许独立 sketch 视图或真实页外折叠区两种形态（B5 新增「示意载体放置」）；G6 浏览器断言示意隔离＋关标注后页面无 `.np`。D 节追加新 REQ 流程加 W1 判定步
- 2.3.0 — 非页面功能开关 `with_np`（默认开）＋非页面二分色：接口／定时任务／数据模型等无前端界面的需求，默认仍生成示意载体但**必须挂 `.np`**——主题新增 `--np` 三 token（低饱和紫 `#6b5b95`，与蓝/绿/橙/红四色相错开、饱和度最低）＋虚线边框＋左上「非页面」角标＋`.reqtag.np` 紫虚线徽标，评审扫一眼分清产品页面与示意。关闭后不虚构载体，只在最相关真实页放 `.reqtag.np` 作溯源入口。B2 加 `np:true` 字段、B5 加「非页面功能承载」唯一口径（按语义选形：接口→请求面板/定时任务→时间线/模型→ER 简表）、B3 加二分色规则。lint⑩ 新增：`np:true` ⇔ 徽标落在 `.np` 载体内（两态分别断言）＋反向防真实页面被误标；`--no-np` 对应生成开关。style-default.md 加 token/分段/「二分不可破」规则
- 2.2.0 — 可插拔样式主题 `theme`（默认 `default`）：新增 `assets/themes/default.css`（报告组件原型 v0.0.2 的 `<style>` 块原样提取，16 个 `:root` token＋完整 DOM 类名约定写在文件头）与 `references/style-default.md`（设计体系速查）。B1 改为「`<style>`＝主题文件原样内嵌，禁 `<link>` 外挂」，B3 视觉默认值改指向主题文件；D 节新增「新增样式主题」流程——日后扩展其他样式只加 `assets/themes/<name>.css`＋说明文档，不改规范正文
- 2.1.0 — 验收内容开关 `with_ac`（默认关）：默认不生成验收内容——卡片 MD 不出【2.验收标准】节（节编号固定不前移，后续仍为【3】【4】）、STORIES 不带 `acs[]`、抽屉不出【4.验收 GWT】、不定义 `locateFromAC`；用户明示「带验收」才打开。C3/AC 相关 lint 与浏览器 G2 仅打开时适用。lint-prototype.py 新增 `--with-ac`（须与生成开关一致，错配即红：关闭态出现 acs/AC 条目、打开态缺 acs 均报红）与 `--help`（含未知选项报错，退出码 2）
- 2.0.4 — 逻辑不自洽事故驱动：C2 增「正常逻辑优先」（验证按钮必须标注「仅限需求验证」且样式区分，禁止冒充正常功能入口）与「seed 一致性」（派生渲染单一事实源，lint⑨ 对账）
- 2.0.3 — 评审修复轮③（round-3 六项）：FN_REGISTRY 键集改 node 沙箱 Object.keys 单次求值（根治字符串内括号/async 简写/注释三类误判，同时覆盖键集与求值崩溃检测）；④ AC 全格式断言＋1..n 连续；⑧ 描述补齐（goal/userStory/live path/act 存在性）；CHANGELOG 补 2.0.2
- 2.0.2 — 评审修复轮②（round-2 九项＋round-3 六项）：FN_REGISTRY 改 node 沙箱 Object.keys 提取（根治字符串内括号/async 简写两类误判）；dry-run 包装分流（async 箭头/function 原样包）；探针崩溃报红；④ AC 全格式断言＋1..n 连续；⑧ 增强（goal/userStory/live path/act 存在性）；版本化标题正则泛化；③ 档位限定 select#fault；死代码清理
- 2.0.1 — 评审修复轮①（round-1 13 项）：lint② dry-run 真跑 node；lint⑥ 剔除 STORIES 后按三类载体匹配；lint⑧ schema 校验；lint① data-id 守卫＋动态 id 降提示；MD 标题门（## REQ 二级红＋版本化节标题红）；lint⑦ 正则加严（AC\d+/全角空格/set+条数+重复）；B2 demo.note 字段；STORIES 纯 JSON 排版约束
- 2.0.0 — 结构化重构（breaking：卡片节标题不带版本号、版本进字段表，存量卡片需同步）：唯一权威数据模型节（B2 schema+JSON 样例+双投影映射表）；两套四节声明为投影关系并统一标题层级；AC 编号＝父 story.id 前缀；定位入口收敛 locateFromCard/locateFromAC；三种定位路径状态矩阵；六机制 pendingOp 判定标准；C1-C3 契约整合（徽标不变量/定位即展示四连/自然可达性 demo.path 可执行序列/覆盖阈值 90/10/5）；交付门 lint 七项+浏览器 G1-G5；git/MR/worktree 运维外移 references/ops-notes.md；事故注记统一〔事故〕短格式；输入判定三分支；Market 私锚定清理。依据：glm-5.3/5.4 两轮独立评审（13+17 findings，四个核心判断两轮收敛）
- 1.9.0 — 徽标一致性契约（全载体含弹窗）＋定位切换先关旧 modal
- 1.8.0 — 自然可达性契约（demo 载体禁演示孤岛）
- 1.7.0 — target schema 强制项（act/fn 二选一、落点无条件渲染）＋定位即展示契约＋产物 lint
- 1.6.0 — AC 级演示映射（demo 字段＋locateFromAC＋覆盖表交付门）
- 1.5.0 — 卡片四节式＋原型交互六机制（去项目私有锚定）
