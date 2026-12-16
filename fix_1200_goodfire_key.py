# -*- coding: utf-8 -*-
"""修正 12:00 巡检中 Goodfire 覆盖表 key（$200 被 shell 展开误写为 M）。"""
import json

BASE = os.path.dirname(os.path.abspath(__file__)) if False else "."
NEWS = "data/news.json"
TITLE_OV = "data/titles_override.json"
SUMMARY_OV = "data/summaries_override.json"

REAL_TITLE = "Goodfire bags $200M in funding to help frontier labs understand their AI model\u2019s behavior"
BAD_TITLE = "Goodfire bags M in funding to help frontier labs understand their AI model\u2019s behavior"
TITLE_ZH = "Goodfire 完成 2 亿美元融资，帮助前沿实验室理解其 AI 模型行为"
SUMMARY_ZH = "通过逆向工程大语言模型、解释其运作方式来推进 AI 安全的初创公司 Goodfire AI Inc. 今日表示，已完成 2 亿美元 C 轮融资。Goodfire 致力于帮助前沿实验室理解并控制其 AI 模型的行为。"

import os


def load(p):
    with open(os.path.join(BASE, p), "r", encoding="utf-8") as f:
        return json.load(f)


def dump(p, d):
    with open(os.path.join(BASE, p), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def main():
    news = load(NEWS)
    tov = load(TITLE_OV)
    sov = load(SUMMARY_OV)
    items = news["items"] if isinstance(news, dict) else news

    # 修正覆盖表键
    removed = 0
    if BAD_TITLE in tov:
        del tov[BAD_TITLE]
        removed += 1
    if BAD_TITLE in sov:
        del sov[BAD_TITLE]
    tov[REAL_TITLE] = TITLE_ZH
    sov[REAL_TITLE] = SUMMARY_ZH

    # 回填 data/news.json
    hit = 0
    for it in items:
        if it.get("id") == "eb7ed9245df4568b19abdca2603eccaa" or it.get("title") == REAL_TITLE:
            it["title"] = REAL_TITLE
            it["title_zh"] = TITLE_ZH
            it["summary_zh"] = SUMMARY_ZH
            it["translated"] = True
            it["method"] = "manual"
            hit += 1

    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print(f"修正完成：覆盖表错误键移除 {removed}，data 回填 {hit} 条")


if __name__ == "__main__":
    main()
