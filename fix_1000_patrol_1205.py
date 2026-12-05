# -*- coding: utf-8 -*-
"""10:00 例行巡检：对本轮首轮抓取新增的 1 条资讯做定点人工定稿。

NLLB 机翻硬伤：
  - "faults its own bosses" 被译成「错误了自己的老板」（faults 在此为动词「归咎/指责」）；
  - "tone at the top" 是内控/公司治理术语，指「高层基调」，被误译为「顶部调度」。

沿用既有流程：备份 -> 回填 data/news.json -> 写两份 JSON 覆盖表 ->
regen_overrides.py 固化到代码层 -> report.main() 重建摘要报告。
不做全量 retranslate.py，避免覆盖历史人工定稿。
"""
import json
import os
import shutil

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "1000patrol1205"

FIX = {
    "In new SEC filing, Nvidia faults its own bosses as Huang probe continues": (
        "随着对黄仁勋的调查持续，NVIDIA 在最新 SEC 文件中归咎于自家高管",
        "在解释季度报告为何延迟提交时，该公司将原因指向「高层基调」（tone at the top）存在问题——这是内控与公司治理领域的术语，指管理层为合规与道德行为定下的基调。",
    ),
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    for p in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(p, p + ".bak." + STAMP)

    data = load(DATA)
    hits = 0
    for it in data["items"]:
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1

    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    report.main()

    print("[fix] 定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 总条目 %d，覆盖表 标题 %d / 摘要 %d"
          % (len(data["items"]), len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
