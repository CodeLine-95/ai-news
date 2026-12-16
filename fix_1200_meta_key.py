# -*- coding: utf-8 -*-
"""12:00 巡检补漏：12:06 refresh 新抓到的 Meta/Muse 条 NLLB 硬伤定稿。

标题 "Meta brings Muse to India after forcing Instinct off WhatsApp"
被译成「在强迫本能关闭 WhatsApp 之后，Meta 带来了 Muse 到印度」，
其中 Instinct（聊天机器人公司）误译为「本能」，forcing...off 语义生硬。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

REAL_TITLE = "Meta brings Muse to India after forcing Instinct off WhatsApp"
TITLE_ZH = "Meta 将 Muse 引入印度，此前已迫使 Instinct 退出 WhatsApp"
SUMMARY_ZH = "Muse 应用在印度首发时仅支持 iOS 平台。"


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def main():
    news = load(NEWS)
    tov = load(TITLE_OV)
    sov = load(SUMMARY_OV)
    items = news["items"] if isinstance(news, dict) else news
    hit = 0
    for it in items:
        if it.get("title") == REAL_TITLE or it.get("iso", "").startswith("2026-12-16T11:42"):
            it["title"] = REAL_TITLE
            it["title_zh"] = TITLE_ZH
            it["summary_zh"] = SUMMARY_ZH
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    tov[REAL_TITLE] = TITLE_ZH
    sov[REAL_TITLE] = SUMMARY_ZH
    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print("Meta/Muse 定稿回填:", hit, "条")


if __name__ == "__main__":
    main()
