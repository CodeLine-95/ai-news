# -*- coding: utf-8 -*-
"""10:30 例行巡检定点人工定稿：本轮调度新抓 1 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过 10:00 整点调度；10:29 平台拉起 main.py 后调度线程于 10:30
补抓 1 条（SiliconANGLE：Perplexity AI 融资，总数 3019）。引擎已用 NLLB
回填译文，但专名与成语误译严重（Perplexity→"迷的"、paying off→"付出代价"、
bumper funding round→"巨大的融资"），遂按英文原文人工定稿，写入 news.json、
两覆盖表；随后用 scripts/regen_overrides.py 同步到代码层 manual_overrides.py。

无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Perplexity AI reveals Nvidia backed it with fresh funding at a cool $35B valuation": {
        "title_zh": "Perplexity AI 披露 Nvidia 加持新一轮融资，估值达 350 亿美元",
        "summary_zh": "人工智能搜索引擎 Perplexity AI Inc. 押注自主智能体的大胆策略似乎正在见效——公司今日披露了一轮大额融资，并公布了亮眼的营收数据。",
    },
}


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
        en = it.get("title", "")
        if en in POLISH:
            it["title_zh"] = POLISH[en]["title_zh"]
            it["summary_zh"] = POLISH[en]["summary_zh"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for en, v in POLISH.items():
        tov[en] = v["title_zh"]
        sov[en] = v["summary_zh"]

    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print(f"人工定稿回填完成：{hit} 条资讯，{len(POLISH)} 条覆盖表")
    for en, v in POLISH.items():
        print("  -", v["title_zh"])


if __name__ == "__main__":
    main()
