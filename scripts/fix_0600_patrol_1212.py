# -*- coding: utf-8 -*-
"""06:00 巡检：定稿本轮 1 条 NLLB 机翻中的语义硬伤。

本轮 06:00 整点抓取新增 1 条（2026-12-12 05:47 The Verge：
Senate Advances Bill to Let President Appoint Copyright Chief）。
机翻把 "advances" 误译为「提前通过」（实为「推进」）、把
"Copyright Chief" 误译为「版权负责人」（实为美国版权局局长），
摘要中 "invoked cloture" 误译为「引用结束」、85-14 票数关系混乱。
本脚本把人工定稿合并进 data/ 的 JSON 覆盖表并回填 news.json，
随后由 scripts/regen_overrides.py 同步到代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")
SUFFIX = ".bak.0600patrol1212"

FIXES = [
    {
        "title": "Senate Advances Bill to Let President Appoint Copyright Chief",
        "title_zh": "参议院推进法案：版权局局长改由总统任命",
        "summary_zh": (
            "美国参议院于 2026 年 12 月 11 日推进一项政府拨款方案，拟将版权局局长（Register of Copyrights）"
            "改为总统任命、须经参议院确认的职位，并让版权局脱离国会图书馆的管辖。表决以 85 票赞成、"
            "14 票反对、1 票未投票通过终结辩论动议，限制进一步辩论，推动参议院就众议院版本作出决定；"
            "但拨款方案与版权改革条款尚未正式立法。"
        ),
    },
]


def merge(path, updates, suffix):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    shutil.copyfile(path, path + suffix)
    before = len(data)
    data.update(updates)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix] %s: %d -> %d" % (os.path.basename(path), before, len(data)))


def main():
    with open(NEWS, "r", encoding="utf-8") as f:
        news = json.load(f)
    items = news.get("items", [])
    title_updates = {}
    summary_updates = {}
    total_hits = 0
    shutil.copyfile(NEWS, NEWS + SUFFIX)

    for fix in FIXES:
        hits = [it for it in items if (it.get("title") or "").strip() == fix["title"]]
        if not hits:
            raise SystemExit("[fix] 未找到目标条目，终止: " + fix["title"])
        en = hits[0]["title"].strip()
        title_updates[en] = fix["title_zh"]
        summary_updates[en] = fix["summary_zh"]
        for it in hits:
            it["title_zh"] = fix["title_zh"]
            it["summary_zh"] = fix["summary_zh"]
            it["translated"] = True
            it["method"] = "nllb+manual"
            total_hits += 1

    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False, indent=2)
    merge(T_JSON, title_updates, SUFFIX)
    merge(S_JSON, summary_updates, SUFFIX)

    import report
    report.main()
    print("[fix] 已回填 %d 条并重建摘要报告" % total_hits)


if __name__ == "__main__":
    main()
