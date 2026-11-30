#!/usr/bin/env python3
"""lint-prototype.py — prd-interactive-prototype 交付门静态检查（SKILL.md C 节 lint①-⑨）。运行 --help 查看用法。"""
import json, re, sys, subprocess, tempfile, os
from shutil import which

def fail(msgs, code, detail):
    msgs.append(f"✕ [{code}] {detail}"); return 1
def ok(msgs, code, detail):
    msgs.append(f"✓ [{code}] {detail}"); return 0

USAGE = """用法:
  python3 scripts/lint-prototype.py <原型.html> [卡片.md] [--with-ac]
  python3 scripts/lint-prototype.py --help

参数:
  <原型.html>      必填。自包含 HTML 原型(含 window.STORIES 与 FN_REGISTRY)
  [卡片.md]        可选。需求卡片 MD, 传入后启用 lint⑦ 双源对账
  --with-ac        可选, 默认关。验收内容开关, 须与生成原型时的 with_ac 一致:
                    不加  → 校验"无验收内容": STORIES 不得带 acs 字段、卡片 MD 不得含 AC 条目
                            (lint④ 反向断言, ⑦ 只对账 REQ, ⑧ 反向断言 acs 缺省)
                    加上  → 按全套验收条款校验: acs 必填、ac.id=父id-ACn 且 1..n 连续、
                            MD↔STORIES AC 集合对账、demo.how/fn|act/path/note 合规
  -h, --help       显示本说明并退出

退出码:
  0 全绿 / 1 有红项 / 2 参数错误(含未知选项)
"""

def main():
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__.strip() if __doc__ else "lint-prototype.py"); print(); print(USAGE); sys.exit(0)
    unknown = [a for a in args if a.startswith("-") and a not in ("--with-ac",)]
    if unknown:
        print(f"未知选项: {unknown}\n"); print(USAGE); sys.exit(2)
    with_ac = "--with-ac" in args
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
