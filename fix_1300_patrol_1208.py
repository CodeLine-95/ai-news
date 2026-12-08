# -*- coding: utf-8 -*-
"""13:00 巡检：定稿 12:00 与 12:25 两条新增条目的机翻，并写入持久覆盖表。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Cognichip Brings AI Chip Design to Japan Through Macnica": (
        "Cognichip 携手 Macnica 将 AI 芯片设计带入日本",
        "Macnica 旗下 Altima 公司将帮助日本芯片制造商测试并部署 Cognichip 的 "
        "ACI Enterprise 平台，同时提供本地工程支持与培训。",
    ),
    "Tahaluf to Deploy Context Labs AI Distillery for UAE Customers": (
        "Tahaluf 将在阿联酋为客户部署 Context Labs 的 AI Distillery",
        "Context Labs 与 Tahaluf 于 2026 年 12 月 8 日在 GITEX Global 2026 上"
        "签署谅解备忘录。根据备忘录，Tahaluf 将成为 Context Labs 的 AI Distillery "
        "在阿联酋的首选系统集成与客户服务合作伙伴，面向政府和企业客户开展集成与"
        "部署规划；这并非已完成客户上线。",
    ),
}


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    data = load(DATA)
    items = data["items"] if isinstance(data, dict) else data
    titles = load(T_OVERRIDE)
    summaries = load(S_OVERRIDE)

    hit = set()
    for it in items:
        en = (it.get("title") or "").strip()
        if en in POLISH:
            zh_title, zh_summary = POLISH[en]
            it["title_zh"] = zh_title
            it["summary_zh"] = zh_summary
            it["translated"] = True
            it["method"] = "nllb+manual"
            titles[en] = zh_title
            summaries[en] = zh_summary
            hit.add(en)

    assert hit == set(POLISH), "未命中全部目标条目: %s" % (set(POLISH) - hit)
    save(DATA, data)
    save(T_OVERRIDE, titles)
    save(S_OVERRIDE, summaries)
    print("定稿完成：%d 条新条目机翻已人工润色并写入覆盖表" % len(hit))


if __name__ == "__main__":
    main()
