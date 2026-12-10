#!/usr/bin/env python3
"""标签互斥校验（data-report 标签体系，CE 无 scoped 的脚本兜底）。

用法:
  labels-lint.py "<labels 逗号串>" [<labels 串>...]
  labels-lint.py < 清单          # 每行: issue<TAB>labels | mr<TAB>labels | #32<TAB>labels | !73<TAB>labels

规则（label-system/SKILL.md）:
  类别组 7 个: 需求/缺陷/技术债/配置/测试对齐/调查结论/复核 —— issue 恰好 1 个；MR 1 个
  状态组 2 个: 待拍板/待确认 —— issue 0 或 1 个；MR 不贴
  场景组 2 个: 生产/联调 —— issue 0~2 个；MR 不贴
  来源族 review-YYYY-MM-DD: 仅 issue，不计入互斥
退出码: 0 全部合规 / 1 有不合规 / 2 用法错误
"""
import re
import sys

CATEGORIES = {"需求", "缺陷", "技术债", "配置", "测试对齐", "调查结论", "复核"}
STATUSES = {"待拍板", "待确认"}
SCENES = {"生产", "联调"}
SOURCE_RE = re.compile(r"^(review|src-[a-z]+)-\d{4}-\d{2}-\d{2}$")
KNOWN = CATEGORIES | STATUSES | SCENES


def check(kind, raw):
    labels = [x.strip() for x in raw.split(",") if x.strip()]
    errs = []
    cats = [l for l in labels if l in CATEGORIES]
    stats = [l for l in labels if l in STATUSES]
    scenes = [l for l in labels if l in SCENES]
    srcs = [l for l in labels if SOURCE_RE.match(l)]
    others = [l for l in labels if l not in KNOWN and not SOURCE_RE.match(l)]

    if len(cats) != 1:
        errs.append("类别组须恰好 1 个，现有 %d 个（%s）；合法: %s" % (
            len(cats), ",".join(cats) or "无", "/".join(sorted(CATEGORIES))))
    if kind == "issue":
        if len(stats) > 1:
            errs.append("状态组互斥（最多 1 个），现有: %s" % ",".join(stats))
    else:  # mr
        if stats:
            errs.append("状态组只贴 issue，MR 不贴: %s" % ",".join(stats))
        if scenes:
            errs.append("场景组只贴 issue，MR 不贴: %s" % ",".join(scenes))
        if srcs:
            errs.append("来源标签只贴 issue，MR 不贴: %s" % ",".join(srcs))
    for l in others:
        if l.startswith("DEPRECATE_"):
            errs.append("已废弃标签勿再使用: %s" % l)
        else:
            errs.append("未知标签「%s」（不在类别/状态/场景/来源族内）" % l)
    return errs


def main(argv):
    if len(argv) >= 2 and not argv[1].startswith("-"):
        items = []
        # 形态1: labels-lint.py "<labels>" —— 默认按 issue 校验
        for t in argv[1:]:
            items.append(("issue", t))
    elif len(argv) == 1:
        stdin = sys.stdin
        reconfigure = getattr(stdin, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8")
        items = []
        for raw in stdin:
            raw = raw.rstrip("\n")
            if not raw.strip():
                continue
            head, sep, labels = raw.partition("\t")
            head = head.strip() or ""
            kind = None
            if head.lower() in ("issue", "mr"):
                kind = head.lower()
            elif head.startswith("#"):
                kind = "issue"
            elif head.startswith("!"):
                kind = "mr"
            else:
                kind = None
            if not kind or not sep:
                print("用法错误 | %r | 每行须为 issue<TAB>labels 或 mr<TAB>labels" % raw, file=sys.stderr)
                return 2
            items.append((kind, labels))
    else:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    if not items:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    bad = 0
    for kind, raw in items:
        errs = check(kind, raw)
        if errs:
            bad += 1
            print("%s | %s | %s" % (kind, raw, "；".join(errs)))
    print("合规 %d / 违规 %d" % (len(items) - bad, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
