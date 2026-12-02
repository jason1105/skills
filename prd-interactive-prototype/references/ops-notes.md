# prd-interactive-prototype · 运维备忘

随 SKILL.md 主规范外移的仓库运维细节。主规范只保留交付要求，本文件承载操作细节。

## 全仓唯一原型的 MR 纪律

- 原型入库走 MR 后，回复必须带**分支名＋HEAD 短 sha**——用户常拿旧 commit 的文件验收新特性，白报一轮缺陷〔事故〕实测两次
- 任务 MR 开着时用户随时可能点合并：**推后续 commit 前先查 MR state**（`glab api projects/<id>/merge_requests/<iid>` 看 state），发现已 merged 就同分支重开 follow-up MR（diff 对 master 自动只剩合并点之后的新 commit，描述 Refs 原议题）——否则新 commit 挂在已合并 MR 的认知里，交付汇报漏一件
- 多个 skill 共用此纪律：合并一律经 MR/GitLab 侧执行，禁止本地 merge+push 默认分支

## 三件套定位与写入

- 用户会移动目录（说「我移动到了这里」给的可能是新基准文档路径）。用 `mdfind -name`/`find` 按文件名全盘搜确认三件套现址；同名前缀三件应同目录（MD↔HTML 相对链接依赖同目录）
- 找到后 `read_file` 全量再改——`write_file` 有 stale 保护，没读过就整写会被拒，这是提示先读，不是绕过的信号

## master 主仓被 worktree 占用

`git checkout master` 报 "already used by worktree" 时：`git worktree add <scratch>/wt-master origin/master` 开独立工作树，在其上建分支干活，push 后开 MR。scratch worktree 不会被自动清理，含未合并改动时提醒用户勿删。

## 原型 HTML 批量文本手术

- python 字符串替换做批量改动时，定向 replace 与兜底插入两条路径可能都命中造成重复插入——**每次插入后 `grep -c` 验证目标片段出现次数**
- 改完先过**语法门**：抽出 `<script>…</script>` 块写临时文件跑 `node --check`。JS 单引号串内 `\'` 在 python 源码须写 `\\'`，写成 `''` 即语法错——整页脚本中断，症状是 `S is not defined`/STORIES undefined，node --check 秒级定位而浏览器里才显形
- 语法门过后必跑浏览器回归（卡片行数／定位链双向／视图渲染），不要只看文件写成功

## 首建原型的实现顺序与 lint 盲区（58 卡原型实战）

- **先写数据再写页面**：卡片 MD → 脚本抽取 STORIES（每条一行 JSON）→ 注入 HTML 骨架 → 再写视图 JS。STORIES 块放 `<script>` 最前，视图 JS 才能读 `ST_BY_ID`
- **lint⑥/⑩ 只认字面**：徽标必须以 `reqtag('REQ-x')` **字面**出现在源码里；`reqtag(var)`/`reqtags([...])` 变量形式扫不到。做法：①每个视图末尾挂「静态徽标索引」把全部 REQ 以字面渲染一次（也方便评审）；②真实功能位仍按 id 字面挂徽标。⑩ 对 JS 渲染型原型：`data-sketch` section 视为整体 `.np`，`npCard(title,'REQ-x')` 构造调用的 REQ 也计入 .np 载体
- **FN_REGISTRY 必须 node 沙箱可求值**：lint② 把对象体单独喂 node，简写键 `navTo,` 会 ReferenceError。写法：引号键 + 箭头包装 `'go_X': () => go_X()`；每条 story 的 `target.fn` 指向一个 `go_<id>` 函数（内部调通用 `locateREQ(id)`）
- **target 必填 fn|act**（⑧）：定位逻辑别写在 if 分支里靠 view 推断，按 id 分派到 `go_` 函数
- **「定位即展示」对弹窗内徽标**：定位到 modal 内的 REQ 必须打开弹窗并把落点滚进容器中央（`mb.scrollTop += 落点相对位置 - 容器半高`），否则弹窗底部 `.muted` 行的徽标永远在视口外
- **rAF 在后台 tab 被节流**：harness/无头环境 `requestAnimationFrame` 和短 `setTimeout` 可延迟 500ms-1s，断言等待要 ≥1.5s 或用 `Page.addScriptToEvaluateOnNewDocument` 注入 `window.confirm=()=>true` 防 formDirty 的 confirm 卡死 CDP。真机前台不受影响；原型内部用 `afterPaint(fn)`（rAF 优先、40ms 兜底）保证滚入视口必执行
- **`e.checked` 不是事件属性**：checkbox onchange 里读 `e.target.checked`，写成 `e.checked` 永远 undefined → 开关只关不开
- **重复挂载**：`render()` 总控挂索引后，子视图 `return html + index()` 别再挂——每视图两份索引、np 统计翻倍
- **seed 日期键**：`EV-20261130-001` 这种编号与 `'2026-11-30'` 比较要 `ev.slice(3,11)===date.replace(/-/g,'')`，`includes` 对不上 → 统计卡全 0

## skill 正本与装回

- 正本：`~/.agents/skills/prd-interactive-prototype/`（skills 仓 git 管理，remote github jason1105/skills）
- 旧路径 ~/MyProjects/lvwei/ai/skills 已废
- 装回：`npx skills add <仓库> -g --skill prd-interactive-prototype`
- `skill_manage` 对 CLI 软链 skill 报 not found 属正常（skill_view 仍可读）——直接改正本仓，勿在安装层重建
