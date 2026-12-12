# -*- coding: utf-8 -*-
"""2026-12-12 19:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

本轮 18:00~19:00 抓取新增 1 条英文资讯（method=nllb），核对英文原文后定稿。
典型硬伤：标题 "Here's How It Works" 直译为「这里是它如何工作的」，
摘要 "suspend chats" 漏译「暂时」、语感生硬。定稿后写三层覆盖表
（JSON 表 + news.json + 代码层 manual_overrides.py）。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "WhatsApp Is Launching a Scam Alert Tool. Here’s How It Works": {
        "title": "WhatsApp 推出诈骗预警工具，一文看懂它如何运作",
        "summary": "这项新功能借助设备端本地运行的 AI 检测潜在诈骗行为，可临时中止可疑聊天，并提供替代操作以保护用户安全。",
    },
    "OpenAI reportedly misses nearly all November targets while still eyeing a 2027 IPO": {
        "title": "据报道：OpenAI 11 月几乎未达标，但仍瞄准 2027 年 IPO",
        "summary": "据《华尔街日报》报道，OpenAI 在 11 月几乎未完成全部季度目标，企业业务较目标低 42%，主要原因是 GPT-6.2 Astra 发布表现疲软。尽管如此，公司仍坚持在 2027 年上半年上市的计划——若不想被 Anthropic 甩在身后，它必须这么做。",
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
            fix = FINAL[eng]
            it["title_zh"] = fix["title"]
            it["summary_zh"] = fix["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, fix in FINAL.items():
        titles[eng] = fix["title"]
        summaries[eng] = fix["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)
    print("已定稿条目:", hit)


if __name__ == "__main__":
    main()
