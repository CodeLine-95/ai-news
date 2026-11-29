# -*- coding: utf-8 -*-
"""12:00 例行巡检：人工定稿 1 条 NLLB 误译。

本轮 12:00 整点抓取新增条目：
  Unite.AI《Samsung Electronics Plans CES Debut for Humanoid Prototype》
  标题把 Humanoid Prototype 直译为「人类原型」（同条摘要已正确译为
  「人形机器人原型」），属术语硬伤，定稿标题为「三星计划在 CES 首发人形机器人原型」。

固化三层（与既有巡检惯例一致）：
  1) data/news.json 内条目直接回填
  2) data/titles_override.json / data/summaries_override.json（JSON 层）
  3) scripts/regen_overrides.py 同步到 manual_overrides.py（代码层）
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

FIXES = [
    {
        "match": "Samsung Electronics Plans CES Debut for Humanoid Prototype",
        "title_zh": "三星计划在 CES 首发人形机器人原型",
        "summary_zh": (
            "路透社 2026 年 11 月 29 日报道，据一位知情人士透露，三星电子已向董事会"
            "展示了其首个人形机器人原型，并计划在 1 月于拉斯维加斯举行的国际消费电子展"
            "（CES）上公开发布。三星拒绝置评。该人士因原型尚未公开亮相而匿名发言，"
            "并称 1 月的展示仍属计划，并非三星已确认的公告。"
        ),
    },
]


def main():
    with open(os.path.join(DATA, "news.json"), encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"] if isinstance(db, dict) else db

    tpath = os.path.join(DATA, "titles_override.json")
    spath = os.path.join(DATA, "summaries_override.json")
    tov = json.load(open(tpath, encoding="utf-8")) if os.path.exists(tpath) else {}
    sov = json.load(open(spath, encoding="utf-8")) if os.path.exists(spath) else {}

    changed = 0
    for fx in FIXES:
        for it in items:
            if fx["match"].lower() in (it.get("title") or "").lower():
                en = it["title"]
                if it.get("title_zh") != fx["title_zh"]:
                    it["title_zh"] = fx["title_zh"]
                    it["method"] = "nllb+manual"
                    changed += 1
                    print("[fix] title:", en[:60], "->", fx["title_zh"])
                if it.get("summary_zh") != fx["summary_zh"]:
                    it["summary_zh"] = fx["summary_zh"]
                    changed += 1
                    print("[fix] summary:", en[:60])
                tov[en] = fx["title_zh"]
                sov[en] = fx["summary_zh"]

    json.dump(tov, open(tpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(sov, open(spath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(db, open(os.path.join(DATA, "news.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("[fix] 变更 %d 处 | 覆盖表 标题 %d 条 / 摘要 %d 条"
          % (changed, len(tov), len(sov)))


if __name__ == "__main__":
    main()
