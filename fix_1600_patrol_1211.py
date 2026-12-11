# -*- coding: utf-8 -*-
"""2026-12-11 16:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

本轮 16:00 整点抓取新增 1 条英文资讯（TechCrunch，method=nllb）。
硬伤：产品名 Instinct 被译作「本能」；"ahead of WhatsApp removal"
指 Meta 在 WhatsApp 上移除竞品 AI 智能体之前，原译「在 WhatsApp 删除之前」
语义不通。定稿后写四层覆盖表，保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "AI agent Instinct rolls out its own app ahead of WhatsApp removal": {
        "title": "在 Meta 将竞品 AI 智能体移出 WhatsApp 之前，Instinct 抢先推出自有应用",
        "summary": "Instinct 并非唯一一个被 WhatsApp 移除的 AI 智能体；Twin 等初创公司同样面临这一处境。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
