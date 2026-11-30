# 默认样式主题（theme=default）

文件：`assets/themes/default.css`（约 11.7KB，148 行）。原型 `<style>` 块的原样内嵌来源，配套 SKILL.md B1 `theme` 参数。

## 来源

报告组件 v1.0 可交互原型 v0.0.2（glm5.4 生成、经 2.0.x 多轮评审修复）的 `<style>` 块，2026-11-30 提取。该原型的抽屉／徽标／定位条／验证按钮等类名即 SKILL.md B3／C2 所述约定，故这份样式与现行规范天然配套。

## 设计体系

| 维度 | 取值 |
| --- | --- |
| 主色 `--accent` | `#2f5bea`（蓝），软底 `--accent-soft: #e8eefe` |
| 语义色 | ok `#1f9d63`／warn `#c07d10`／err `#cf3c3c`，各配 `-soft` 软底 |
| **非页面色 `--np`** | `#6b5b95`（低饱和紫），软底 `--np-soft: #eeeaf5`，虚线边 `--np-line: #cfc6e3`——与蓝/绿/橙/红四色相全部错开且饱和度最低 |
| 中性色 | 页面底 `--bg: #f4f6f9`、面板 `#fff`、边线 `--line: #e3e8ef`、正文 `#1c2333`、次要 `#68738a` |
| 字体 | 正文 `"Microsoft YaHei","PingFang SC",sans-serif` 14px；等宽 `"SF Mono",Menlo,Consolas,monospace`（徽标／编号） |
| 形状 | 卡片圆角 `--r: 12px`、按钮 9px、pill/chip 99px、抽屉左侧圆角 16px |
| 阴影 | 卡片 `0 6px 24px rgba(28,35,51,.08)`；FAB／modal 另有强调阴影 |
| 布局 | 顶栏 sticky 56px；`.layout` 网格 `216px 1fr`（左导航＋主区），主区 max-width 1200px |

## 分段与对应 DOM（节选，完整约定见文件头部注释）

| CSS 分段 | DOM 钩子 | 规范落点 |
| --- | --- | --- |
| 顶栏 | `.topbar` `.brand` `.fault-sw` | B1 故障注入开关 |
| 布局 | `.layout` `.nav button.on` `.main` | B5 视图切换 |
| 视图通用 | `.card` `.row` `.btn[.ghost/.sm]` `.pill.*` `.kv` `table/th/td` | — |
| reqtag 徽标 | `.reqtag` `.reqtag.land-hl` `body.hide-reqtags` | B3／C1，G5 标注开关即切 `hide-reqtags` |
| tabs | `.tabs` `.tab.on` | B5 可见页签条 |
| 抽屉/弹层 | `.modal-mask.show` `.modal .close` | C1 定位先关 modal |
| toast | `#toasts` `.toast[.ok/.err/.warn]` | 3.2s 自动移除（JS 侧） |
| 定位提示条 | `#locbar.show` | C1 定位即展示④ |
| 预览模态 | `.preview-frame` `.preview-page` | 报告类原型专用，可按需删 |
| FAB + 抽屉 | `#fab .badge` `#drawer.open` `.dr-*` `.story(.open/.hl)` | B3 骨架只建一次 |
| AC 块 | `.ac` `.acid` `.ac-demo` `.ac-note` `.ac-none` `.ac-path` `.gwt` | C3（仅 `with_ac`） |
| 验证按钮 | `.btn-verify::before{content:"⚠ 演示 "}` 虚线边框 | C2「仅限需求验证」样式区分 |
| **非页面载体** | `.np`（紫虚线边＋软底＋`::before` 左上「非页面」角标）`.np-badge` `.reqtag.np` `body.hide-np` | B5 非页面功能承载，`with_np` 开关；lint⑩ 对账 |
| 高亮 | `.hl-flash`（0.3s × 6 alternate）；`.np .hl-flash` 改紫描边 | B3 ⑤高亮描边 |

## 使用规则

1. **原样内嵌**到 `<style>`，不 `<link>` 外挂（lint⑤ 零外链）
2. 项目专属样式接在主题之后，**只加类不改主题类**；覆盖视觉优先改 `:root` token
3. DOM 类名／id 必须按约定命名——JS 侧 `$('#drawer')` `'#dr-list'` `'#fab .badge'` 等选择器依赖这些 id
4. 新增主题：复制本文件为 `assets/themes/<name>.css`，保留 DOM 约定只换视觉，在本目录加 `references/style-<name>.md` 说明；SKILL.md 不动
5. **非页面二分不可破**：新主题必须保留 `--np` 三 token 与 `.np`／`.reqtag.np` 规则，且紫色相须与 `--accent`、ok、warn、err 四色错开、饱和度低于主色——这是评审「扫一眼分清产品页面与示意」的依据，不是装饰

## 已知边界

- `.preview-frame/.preview-page` 是报告预览专用，非报告类原型可删
- `@media` 为 0：未做响应式，按评审现场桌面浏览器（≥1280px）设计
- 字体依赖系统自带微软雅黑／PingFang，无 webfont（断网约束）
