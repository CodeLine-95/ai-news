# -*- coding: utf-8 -*-
"""08:00 例行巡检定点人工定稿：本轮补抓 3 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过整点调度；08:11 巡检随平台拉起触发首轮抓取，
补抓 3 条（07:35~07:48 时段），净增 1 条至 3166。引擎就绪后已用
NLLB 回填译文，但专名误译与机翻腔明显（Allstate→"所有州"、
closes $200M investment→"关闭了 2 亿美元的投资"、估值 "21 亿美元"），
遂按英文原文人工定稿，写入 news.json、两覆盖表，并由
scripts/regen_overrides.py 同步到代码层覆盖表。

不运行全量 retranslate.py：那会用模型译文覆盖存量数千条人工定稿。
本轮条目均无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Allstate finally admits massive tech outage was caused by AI-driven cyberattacks": {
        "title_zh": "Allstate 终于承认大规模技术故障由 AI 驱动的网络攻击造成",
        "summary_zh": "这家保险巨头表示，仍在调查事件的范围与影响，但坚称不预计会产生重大财务影响。",
    },
    "AI safety specialist Irregular closes $200M investment": {
        "title_zh": "AI 安全专家 Irregular 完成 2 亿美元融资",
        "summary_zh": "帮助 AI 实验室保护模型安全的初创公司 Irregular Inc. 已筹集 2 亿美元资金。公司今日表示，Greenoaks 领投本轮 B 轮融资，Thrive Capital、Sequoia Capital、Redpoint Ventures、Swish Ventures 及一批天使投资人参投。Irregular 目前估值 15 亿美元。",
    },
    "Goodfire, one of OpenAI’s safety auditors, raises $200M at $2.1B valuation": {
        "title_zh": "OpenAI 安全审计方之一 Goodfire 融资 2 亿美元，估值 21 亿美元",
        "summary_zh": "Goodfire 成立于 2024 年，是 OpenAI 刚聘请的少数几家机构之一，帮助其更好地理解（并控制）所创建的强大模型。",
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
