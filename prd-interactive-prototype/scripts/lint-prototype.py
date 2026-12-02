#!/usr/bin/env python3
"""lint-prototype.py — prd-interactive-prototype 交付门静态检查（SKILL.md C 节 lint①-⑬）。运行 --help 查看用法。"""
import json, re, sys, subprocess, tempfile, os
from shutil import which

def fail(msgs, code, detail):
    msgs.append(f"✕ [{code}] {detail}"); return 1
def ok(msgs, code, detail):
    msgs.append(f"✓ [{code}] {detail}"); return 0

USAGE = """用法:
  python3 scripts/lint-prototype.py <原型.html> [卡片.md] [--with-ac] [--no-np]
  python3 scripts/lint-prototype.py --help

参数:
  <原型.html>      必填。自包含 HTML 原型(含 window.STORIES 与 FN_REGISTRY)
  [卡片.md]        可选。需求卡片 MD, 传入后启用 lint⑦ 双源对账与 ⑪ 判定表对账
  --with-ac        可选, 默认关。验收内容开关, 须与生成原型时的 with_ac 一致:
                    不加  → 校验"无验收内容": STORIES 不得带 acs 字段、卡片 MD 不得含 AC 条目
                            (lint④ 反向断言, ⑦ 只对账 REQ, ⑧ 反向断言 acs 缺省)
                    加上  → 按全套验收条款校验: acs 必填、ac.id=父id-ACn 且 1..n 连续、
                            MD↔STORIES AC 集合对账、demo.how/fn|act/path/note 合规
  --no-np          可选, 默认不加。非页面功能开关, 须与生成原型时的 with_np 一致:
                    不加  → with_np 开(默认): 每个 np:true 的 REQ 页面须有 .np 示意载体承载其徽标
                    加上  → with_np 关: 页面不得有 .np 示意框, np:true 的 REQ 只剩 .reqtag.np 溯源徽标
                    两态都查反向: 无 np 字段的 REQ 其徽标不得落在 .np 载体内(防真实页面被误标)
  ⑪-⑬(无参数)      非页面判定规则, 常开:
                    ⑪ 判定留痕: 每 REQ 必有 npWhy(全部 REQ, 真实页面写「客户操作入口:…」);
                       np 字段与理由语义颠倒 → ⚠ 复核; 传卡片 MD 时其「非页面判定表」须覆盖全部 REQ
                       且「非页面」集合 == STORIES np:true 集合(不等即红)
                    ⑫ 示意不进主导航: <nav> 内入口指向的视图只承载 np 条目或 section 带 sketch/.np → 红
                    ⑬ 示意不入真实页: 非 sketch 的 section[data-view] 内出现 .np 载体 → 红
  -h, --help       显示本说明并退出

退出码:
  0 全绿 / 1 有红项 / 2 参数错误(含未知选项)
"""

def main():
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__.strip() if __doc__ else "lint-prototype.py"); print(); print(USAGE); sys.exit(0)
    unknown = [a for a in args if a.startswith("-") and a not in ("--with-ac", "--no-np")]
    if unknown:
        print(f"未知选项: {unknown}\n"); print(USAGE); sys.exit(2)
    with_ac = "--with-ac" in args
    no_np = "--no-np" in args
    argv = [a for a in args if not a.startswith("-")]
    if len(argv) < 1:
        print(USAGE); sys.exit(2)
    html_path, md_path = argv[0], argv[1] if len(argv) > 1 else None
    t = open(html_path, encoding="utf-8").read()
    msgs, red = [], 0

    # ① 静态 id 唯一 + 动态 id 表达式唯一
    ids = re.findall(r'(?<![\w-])id="([^"$][^"]*)"', t)
    dup = {i for i in ids if ids.count(i) > 1}
    dyn = re.findall(r'id="\$\{([^}]+)\}"', t)
    dupdyn = {d for d in dyn if dyn.count(d) > 1}  # 同表达式多模板: 是否同屏渲染无法静态判定, 降为提示
    if dupdyn:
        msgs.append(f"⚠ [①] 动态 id 表达式多处使用(确认不同屏渲染): {sorted(dupdyn)}")
    if dup: red += fail(msgs, "①", f"静态 id 重复: {sorted(dup)}")
    else: ok(msgs, "①", f"静态 id 唯一({len(set(ids))})")

    # STORIES 提取(纯 JSON 校验)
    m = re.search(r"window\.STORIES\s*=\s*\[(.*?)\n\];", t, re.S)
    stories = None
    if not m:
        red += fail(msgs, "schema", "window.STORIES 未找到(要求 window.STORIES = [ 起始、]; 独占一行、纯 JSON)")
    else:
        try:
            stories = json.loads("[" + m.group(1) + "]")
        except Exception as e:
            red += fail(msgs, "schema", f"STORIES 非合法 JSON(禁尾逗号/注释/单引号): {e}")
    if stories is None:
        print("\n".join(msgs)); print(f"\n❌ {red} 项红"); sys.exit(1)

    # FN_REGISTRY 提取(兼容简写/引号键/箭头函数/任意缩进)
    reg = re.search(r"const FN_REGISTRY\s*=\s*\{(.*?)\n\};", t, re.S)
    # 键集经 node 沙箱 eval 取 Object.keys(手写解析对字符串/注释内括号与 async 简写均不可靠, 见下 dry-run 探针)
    reg_fns = set()
    reg_keys_js = None
    if reg and which("node"):
        with tempfile.TemporaryDirectory() as td:
            kf = os.path.join(td, "keys.js")
            open(kf, "w").write("const FN={" + reg.group(1) + "};console.log(JSON.stringify(Object.keys(FN)));")
            r = subprocess.run(["node", kf], capture_output=True, text=True, timeout=30)
            try:
                reg_keys_js = set(json.loads(r.stdout.strip().splitlines()[-1]))
            except Exception:
                red += fail(msgs, "②", f"FN_REGISTRY 无法在 node 中求值: {(r.stderr or '')[:100]}")

    # 故障档
    fsel = re.search(r'<select[^>]*id="fault"[^>]*>(.*?)</select>', t, re.S)
    faults = set(re.findall(r'<option value="([\w-]+)"', fsel.group(1))) if fsel else set()

    # ② demo.fn 存在 + dry-run(node 真执行)
    all_dms, all_acs = [], []
    for s in stories:
        dms = [a.get("demo", {}) for a in s.get("acs", [])] + ([s.get("target", {})] if s.get("target") else [])
        all_dms.extend(dms); all_acs.extend((s, a) for a in s.get("acs", []))
    fns_used = {dm.get("fn") for dm in all_dms if dm.get("fn")}
    reg_fns = reg_keys_js if reg_keys_js is not None else reg_fns
    dead = {f for f in fns_used if f not in reg_fns}
    if dead: red += fail(msgs, "②", f"demo.fn 死键: {sorted(dead)}")
    else:
        # dry-run: 注册表整体在 node 求值(它本就是合法 JS; 任何解析失败/崩溃=红), 语法错误由语法门兜
        if which("node") and reg:
            with tempfile.TemporaryDirectory() as td:
                pf = os.path.join(td, "dry.js")
                open(pf, "w").write("const FN={" + reg.group(1) + "};console.log(JSON.stringify({keys:Object.keys(FN),ok:1}));")
                r = subprocess.run(["node", pf], capture_output=True, text=True, timeout=30)
                last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
                try:
                    parsed = json.loads(last)
                    if not isinstance(parsed, dict): raise ValueError
                    if reg_keys_js is None: reg_keys_js = set(parsed["keys"])
                    ok(msgs, "②", f"demo.fn 全部存在({len(reg_fns)})且注册表 node 求值通过")
                except Exception:
                    red += fail(msgs, "②", f"dry-run 探针异常(rc={r.returncode}): {(r.stderr or last)[:100]}")
        elif not reg:
            red += fail(msgs, "②", "FN_REGISTRY 未找到")
        else:
            ok(msgs, "②", f"demo.fn 全部存在({len(reg_fns)}); node 缺失跳过 dry-run")
        dead = {f for f in fns_used if f not in (reg_keys_js if reg_keys_js is not None else reg_fns)}
        if dead:
            red += fail(msgs, "②", f"demo.fn 死键: {sorted(dead)}")

    # ③ demo.fault ∈ options
    badf = {dm.get("fault") for dm in all_dms if dm.get("fault") and dm["fault"] not in faults}
    if badf: red += fail(msgs, "③", f"fault 引用不存在档位: {sorted(map(str,badf))}")
    else: ok(msgs, "③", f"demo.fault 全部有档位({len(faults)} 档)")

    # ④ ac.id 前缀 + n 连续(--with-ac 才校验; 关闭时反向断言不得出现 acs)
    if not with_ac:
        has_acs = [s["id"] for s in stories if s.get("acs")]
        if has_acs: red += fail(msgs, "④", f"验收开关关闭但 {len(has_acs)} 条 story 带 acs 字段(未按 with_ac=off 生成), 例 {has_acs[:2]}")
        else: ok(msgs, "④", "验收开关关闭, STORIES 无 acs 字段 ✓")
    else:
        broken = [(s["id"], a["id"]) for s, a in all_acs if not str(a.get("id","")).startswith(s["id"])]
        gaps = []
        for s in stories:
            bad_fmt = [a.get("id") for a in s.get("acs", []) if not re.fullmatch(re.escape(s["id"]) + r"-AC\d+", str(a.get("id","")))]
            nums = sorted(int(m.group(1)) for a in s.get("acs", []) if (m := re.match(r".*-AC(\d+)$", str(a.get("id","")))))
            if bad_fmt or nums != list(range(1, len(nums)+1)): gaps.append(f"{s['id']}" + (f"(畸形:{bad_fmt[:1]})" if bad_fmt else ""))
        if broken: red += fail(msgs, "④", f"AC 前缀断裂 {len(broken)}/{len(all_acs)}, 例 {broken[:2]}")
        elif gaps: red += fail(msgs, "④", f"AC 序号不连续(须 1..n): {gaps[:3]}")
        else: ok(msgs, "④", f"ac.id 前缀+序号连续({len(all_acs)} 条)")

    # ⑤ 零外链(引号可选 + url()/fetch/meta refresh/@import)
    ext = re.findall(r'(?:src|href|srcset)\s*=\s*["\']?(?:https?:)?//[^"\'\s>]+', t)
    ext += re.findall(r'url\(\s*["\']?(?:https?:)?//', t)
    ext += re.findall(r'@import\s+["\']?(?:https?:)?//', t)
    ext += re.findall(r'fetch\(\s*["\']https?://', t)
    ext += re.findall(r'<meta[^>]+http-equiv=["\']?refresh', t)
    if ext: red += fail(msgs, "⑤", f"外链: {ext[:3]}")
    else: ok(msgs, "⑤", "零外链")

    # ⑥ 徽标引用(剔除 STORIES 块后按 载体匹配)
    rest = t.replace(m.group(0), "")
    carriers = set(re.findall(r"data-req=[\"']?(REQ-[\w.-]+)", rest))
    carriers |= set(re.findall(r"reqtag\('(REQ-[\w.-]+)'\)", rest))
    carriers |= set(re.findall(r"locateFromCard\('(REQ-[\w.-]+)'\)", rest))
    st_ids = {s["id"] for s in stories}
    zero = sorted(st_ids - carriers)
    if zero: red += fail(msgs, "⑥", f"页面零徽标 REQ(剔除 STORIES 后无载体): {zero}")
    else: ok(msgs, "⑥", f"全部 {len(st_ids)} REQ 有页面徽标载体")

    # ⑦ 双源对账(set+条数+重复; AC 部分仅 --with-ac)
    if md_path:
        md = open(md_path, encoding="utf-8").read()
        md_req_l = re.findall(r"^### (REQ-[\w.-]+)(?=\s|　|[（(])", md, re.M)
        md_ac_l = re.findall(r"\*\*(REQ-[\w.-]+-AC\d+)\*\*", md)
        md_req, md_ac = set(md_req_l), set(md_ac_l)
        st_ac = {a["id"] for s in stories for a in s.get("acs", [])}
        probs = []
        if md_req ^ st_ids: probs.append(f"REQ 差: MD独有{sorted(md_req-st_ids)[:3]} STORIES独有{sorted(st_ids-md_req)[:3]}")
        if len(md_req_l) != len(stories): probs.append(f"MD 卡片数 {len(md_req_l)} ≠ STORIES {len(stories)}")
        if with_ac:
            if md_ac ^ st_ac: probs.append(f"AC 差: MD独有{sorted(md_ac-st_ac)[:3]} STORIES独有{sorted(st_ac-md_ac)[:3]}")
            if len(md_ac_l) != len(md_ac): probs.append(f"MD AC 有重复({len(md_ac_l)} 行/{len(md_ac)} 个)")
        elif md_ac_l:
            probs.append(f"验收开关关闭但卡片 MD 含 {len(md_ac_l)} 条 AC 条目")
        h2req = re.findall(r"^## (REQ-[\w.-]+)", md, re.M)
        if h2req: probs.append(f"MD 标题层级违规(## REQ 二级): {h2req[:3]}")
        ver_titles = re.findall(r"^#### 【1[.、]?\s*核心口径[^】]*v\d[^】]*】", md, re.M)
        if ver_titles: probs.append(f"MD 节标题带版本号({len(ver_titles)} 处, 版本进字段表)")
        if probs: red += fail(msgs, "⑦", "; ".join(probs))
        elif with_ac: ok(msgs, "⑦", f"卡片MD↔STORIES 一致(REQ {len(md_req)}/AC {len(md_ac)}, 无重复)")
        else: ok(msgs, "⑦", f"卡片MD↔STORIES REQ 一致({len(md_req)}, 验收关闭)")
    else:
        ok(msgs, "⑦", "未传卡片 MD, 跳过")

    # ⑧ schema 校验(acs 相关: --with-ac 时必填且逐条校验, 关闭时不得出现)
    sp = []
    REQ_FIELDS = ["id","name","module","role","pri","goal","userStory","core","points","interact","conf","target"] + (["acs"] if with_ac else [])
    static_ids = set(ids)
    for s in stories:
        sid = s.get("id","?")
        for f_ in REQ_FIELDS:
            if f_ not in s: sp.append(f"{sid} 缺 {f_}")
        tg = s.get("target", {})
        if not tg.get("view"): sp.append(f"{sid} target 无 view")
        if not (tg.get("fn") or tg.get("act")): sp.append(f"{sid} target 无 fn|act")
        if with_ac and not s.get("acs"): sp.append(f"{sid} acs 为空")
        if not str(s.get("npWhy", "")).strip(): sp.append(f"{sid} 缺 npWhy(非页面判定理由, 全部 REQ 必填)")
        for a in s.get("acs", []):
            for k in ("id","given","when","then","demo"):
                if k not in a: sp.append(f"{sid} 某 AC 缺 {k}")
            dm = a.get("demo", {})
            if dm.get("how") not in ("live","note","none"): sp.append(f"{a.get('id')} how 非法")
            if dm.get("how") == "live" and not (dm.get("fn") or dm.get("act")): sp.append(f"{a.get('id')} live 无 fn|act")
            if dm.get("how") == "note" and not dm.get("note"): sp.append(f"{a.get('id')} note 缺注记元素字段")
            if dm.get("how") == "live" and not dm.get("path"): sp.append(f"{a.get('id')} live 缺 path")
            for _k in ("act",):
                _a = dm.get(_k) or (tg.get(_k) if (tg := s.get("target", {})) else None)
                if _a and _a not in static_ids and not _a.startswith("$"): sp.append(f"{a.get('id')} {_k} 指向不存在元素 {_a}")
    if sp: red += fail(msgs, "⑧", f"schema 违规 {len(sp)} 处: {sp[:4]}")
    else: ok(msgs, "⑧", f"schema 全合规({len(stories)} stories)")

    # ⑨ seed 一致性: 定义 bind 'x/y' 与 模板占位符数/实际绑定数 对账(静态字段存在时)
    # (原型若已用派生渲染 defBindProgress, seed 静态字段仅作初始快照——不匹配即红, 防手工双写漂移)
    seed_tpl = {}
    for tm in re.finditer(r"\{id:'(T-\d+)'[^}]*?phList:\[(.*?)\]\}", t, re.S):
        phs = re.findall(r"n:'([\w]+)'", tm.group(2))
        seed_tpl[tm.group(1)] = phs
    seed_bad = []
    for dm_ in re.finditer(r"\{id:'(D-\d+)'[^}]*?tpl:'(T-\d+) v\d+'[^}]*?bind:'(\d+)/(\d+)'", t):
        did, tid, xb, yb = dm_.groups()
        phs = seed_tpl.get(tid)
        if phs is None: continue  # 模板不可解析(结构变化)时跳过
        if int(yb) != len(phs): seed_bad.append(f"{did}: bind 分母 {yb} ≠ {tid} 占位符数 {len(phs)}")
    if seed_bad:
        red += fail(msgs, "⑨", f"seed 一致性: {seed_bad[:3]}")
    else:
        ok(msgs, "⑨", "seed 定义进度分母与模板占位符数一致")

    # ⑩ 非页面标记一致: np:true ⇔ 徽标落在 .np 载体内 (两种 with_np 状态分别断言)
    np_ids = {s["id"] for s in stories if s.get("np") is True}
    NP_CLASS = r"class=(?P<q>['\"])[^'\"]*\bnp\b[^'\"]*(?P=q)"
    # .np 载体段: 静态 <tag class="..np.."> 按同名 tag 深度配对到闭标签
    def _np_segments(text):
        segs = []
        for m in re.finditer(rf"<(\w+)[^>]*{NP_CLASS}[^>]*>", text):
            tag = m.group(1); depth = 0
            for mm in re.finditer(rf"<{tag}\b[^>]*>|</{tag}>", text[m.start():]):
                tok = mm.group(0)
                depth += -1 if tok.startswith(f"</{tag}") else 1
                if depth == 0:
                    segs.append(text[m.start():m.start() + mm.end()]); break
        return "\n".join(segs)
    np_body = _np_segments(rest)
    in_np = set(re.findall(r"data-req=[\"']?(REQ-[\w.-]+)", np_body)) | set(re.findall(r"reqtag\(['\"`](REQ-[\w.-]+)['\"`]", np_body))
    # JS 渲染型原型: 带 data-sketch 的 section 视为整体 .np 载体; 其内调用的卡片构造函数(第二参数为 REQ id)亦计入
    for sm in re.finditer(r"<(\w+)[^>]*\bdata-sketch=[\"'][^\"']+", rest):
        seg = rest[sm.start():]
        # 模板字面量内可能不含闭标签(内容来自其他函数), 用「sketch section 起点到下一个 </section>」近似
        end = seg.find("</section>"); seg = seg[:end] if end > 0 else seg[:6000]
        in_np |= set(re.findall(r"reqtag\(['\"`](REQ-[\w.-]+)['\"`]", seg))
    # 卡片构造函数: name(title, 'REQ-x', ...) 形式, 且其模板根节点挂 .np 系类
    for fn in re.finditer(r"function\s+(\w+)\s*\(\s*\w+\s*,\s*(\w+)\s*,[^)]*\)\s*\{\s*return\s+`<div class=\"[^\"]*\bnp-card\b", rest):
        in_np |= set(re.findall(re.escape(fn.group(1)) + r"\(\s*[^,]+,\s*['\"`](REQ-[\w.-]+)['\"`]", rest))
    np_msg = []
    if no_np:
        # with_np 关: 不得有 .np 示意框(但 .reqtag.np 徽标本身带 np 类, 须排除)
        boxes = [m.group(0) for m in re.finditer(rf"<(\w+)[^>]*{NP_CLASS}[^>]*>", rest) if "reqtag" not in m.group(0)]
        if boxes or "np-badge" in rest: np_msg.append(f"with_np 关闭但页面仍有 .np 示意载体({len(boxes)} 处)")
        # np:true 的 REQ 须有 .reqtag.np: class 含 "reqtag np" 的标签内带 data-req(属性顺序无关), 或 reqtag(X, "np") 调用
        tag_np = set()
        for tag in re.findall(r"<[^>]*reqtag np[^>]*>|<[^>]*np reqtag[^>]*>", rest):
            tag_np |= set(re.findall(r"data-req=.?(REQ-[\w.-]+)", tag))
        tag_np |= set(re.findall(r"reqtag\(\s*[\x60\x27\x22](REQ-[\w.-]+)[\x60\x27\x22]\s*,\s*[\x27\x22]np[\x27\x22]", rest))
        miss = sorted(np_ids - tag_np)
        if miss: np_msg.append(f"np:true 但无 .reqtag.np 溯源徽标: {miss[:3]}")
    else:
        # with_np 开: 每个 np:true 的 REQ 须有 .np 载体承载其徽标
        miss = sorted(np_ids - in_np)
        if miss: np_msg.append(f"np:true 但徽标不在任何 .np 载体内: {miss[:3]}")
    # 反向(两态): 无 np 字段的 REQ 徽标不得落在 .np 载体内
    wrong = sorted(in_np - np_ids)
    if wrong: np_msg.append(f"真实页面 REQ 徽标落在 .np 载体内(误标): {wrong[:3]}")
    if np_msg: red += fail(msgs, "⑩", "; ".join(np_msg))
    else: ok(msgs, "⑩", f"非页面标记一致(np {len(np_ids)} 条, with_np={'关' if no_np else '开'})")

    # ⑪ 判定留痕对账: npWhy 语义与 np 字段互证(⚠) + 卡片 MD 判定表 ↔ STORIES np 集合(红)
    why_msg = []
    why_missing = [s["id"] for s in stories if not str(s.get("npWhy", "")).strip()]
    if why_missing: why_msg.append(f"✕ [⑪] {len(why_missing)} 条 REQ 缺 npWhy, 例 {why_missing[:3]}")
    for s in stories:
        w = str(s.get("npWhy", ""))
        is_np = s.get("np") is True
        if is_np and ("操作入口" in w or "天天用" in w) and "感受" not in w:
            why_msg.append(f"⚠ {s['id']} np:true 但理由写「操作入口」, 判定与理由疑似颠倒, 请按 W1 复核")
        if not is_np and ("感受" in w or "非操作" in w) and "操作入口" not in w:
            why_msg.append(f"⚠ {s['id']} 真实页面但理由写「感受/非操作」, 判定与理由疑似颠倒, 请按 W1 复核")
    md_np = None
    if md_path:
        # 判定表行: | REQ-xxx | 页面|非页面 | 理由 |
        rows = re.findall(r"^\|\s*(REQ-[\w.-]+)\s*\|\s*(页面|非页面)\s*\|", md, re.M)
        md_np = {r for r, v in rows if v == "非页面"}
        md_page = {r for r, v in rows if v == "页面"}
        if not rows:
            red += fail(msgs, "⑪", "卡片 MD 无「非页面判定表」(须全部 REQ 逐条列出: | 编号 | 页面|非页面 | 理由 |)")
        else:
            probs11 = []
            if md_np != np_ids: probs11.append(f"判定表非页面集合≠STORIES np:true: 仅MD{sorted(md_np-np_ids)[:3]} 仅STORIES{sorted(np_ids-md_np)[:3]}")
            covered = md_np | md_page
            if covered != st_ids: probs11.append(f"判定表未覆盖全部 REQ: 缺{sorted(st_ids-covered)[:3]} 多{sorted(covered-st_ids)[:3]}")
            if probs11: red += fail(msgs, "⑪", "; ".join(probs11))
            elif why_missing: msgs.extend(why_msg); red += 1
            elif why_msg: msgs.extend(why_msg)
            else: ok(msgs, "⑪", f"判定留痕一致(np {len(np_ids)}/页面 {len(md_page)}, npWhy 全有且语义互证)")
    elif why_missing:
        msgs.extend(why_msg); red += 1
    elif why_msg:
        msgs.extend(why_msg)
    else:
        ok(msgs, "⑪", f"npWhy 全有且语义互证(np {len(np_ids)} 条); 未传卡片 MD, 判定表未对账")
    if md_path and rows and (md_np == np_ids) and (md_np | md_page == st_ids) and why_msg:
        ok(msgs, "⑪", f"判定表与 STORIES 一致(np {len(np_ids)}/页面 {len(md_page)}); npWhy 语义疑点见上方 ⚠")

    # ⑫ 示意不进主导航: <nav> 内 data-view 指向的视图若只承载 np:true 或 section 带 sketch/.np → 红
    nav_np_msg = []
    nav_views = set()
    nav_m = re.search(r"<nav\b[^>]*>(.*?)</nav>", rest, re.S)
    if nav_m:
        nav_views |= set(re.findall(r"""data-view=["']([^"']+)["']""", nav_m.group(1))) | set(re.findall(r"""navTo\(['"]([\w-]+)['"]\)""", nav_m.group(1)))
        for v in nav_views:
            # 该视图承载的 story
            holders = {s["id"] for s in stories if s.get("target", {}).get("view") == v}
            # 该视图 section 是否 sketch
            sec = re.search(rf"""<(\w+)[^>]*data-view=["']{re.escape(v)}["'][^>]*>""", rest)
            is_sketch_sec = bool(sec and (re.search(r"""\bsketch\b""", sec.group(0)) or re.search(NP_CLASS, sec.group(0))))
            if (holders and holders <= np_ids) or is_sketch_sec:
                nav_np_msg.append(f"nav 入口「{v}」指向示意视图({'只承载 np 条目' if holders and holders <= np_ids else 'section 带 sketch/.np'})")
    if nav_np_msg: red += fail(msgs, "⑫", "; ".join(nav_np_msg))
    else: ok(msgs, "⑫", "主导航无示意视图入口" + (f"(nav {len(nav_views)} 项)" if nav_m and nav_views else ""))

    # ⑬ 示意不入真实页: 非 sketch 的 section[data-view] 起止之间不得有 .np 元素; np 徽标不得落在真实页 section 内
    leak = []
    for sm in re.finditer(r"<(\w+)([^>]*\bdata-view=[\x22\x27]([^\x22\x27]+)[\x22\x27][^>]*)>", rest):
        tag, attrs, v = sm.group(1), sm.group(2), sm.group(3)
        if re.search(r"""\bsketch\b""", attrs) or re.search(NP_CLASS, "<" + tag + attrs + ">"):
            continue
        depth = 0
        for mm in re.finditer(rf"<{tag}\b[^>]*>|</{tag}>", rest[sm.start():]):
            depth += -1 if mm.group(0).startswith(f"</{tag}") else 1
            if depth == 0:
                sec_body = rest[sm.start():sm.start() + mm.end()]; break
        else:
            sec_body = ""
        for nm in re.finditer(rf"<(\w+)[^>]*{NP_CLASS}[^>]*>", sec_body):
            if "reqtag" in nm.group(0): continue
            ctx = re.sub(r"\s+", " ", sec_body[nm.start():nm.start()+90])
            leak.append(f"view {v}: {ctx}")
            break
    if leak: red += fail(msgs, "⑬", f"示意载体嵌入真实页面 section({len(leak)} 处): {leak[:2]}")
    else: ok(msgs, "⑬", "真实页面 section 内无 .np 示意载体")

    # 语法门: 全部 script 块
    if which("node"):
        blocks = re.findall(r"<script(?:\s[^>]*)?>(.*?)</script>", t, re.S)
        blocks = [b for b in blocks if b.strip()]
        if not blocks:
            red += fail(msgs, "语法门", "无 script 块")
        else:
            errs = []
            with tempfile.TemporaryDirectory() as td:
                for i, b in enumerate(blocks):
                    pf = os.path.join(td, f"s{i}.js")
                    open(pf, "w").write(b)
                    r = subprocess.run(["node", "--check", pf], capture_output=True, text=True)
                    if r.returncode: errs.append(r.stderr.strip().splitlines()[-1][:80] if r.stderr else "syntax err")
            if errs: red += fail(msgs, "语法门", f"{len(errs)}/{len(blocks)} 块语法错: {errs[:2]}")
            else: ok(msgs, "语法门", f"node --check {len(blocks)} 块全过")

    print("\n".join(msgs))
    print(f"\n{'✅ 全绿' if red == 0 else f'❌ {red} 项红'}")
    sys.exit(0 if red == 0 else 1)

if __name__ == "__main__":
    main()
