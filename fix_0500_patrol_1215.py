# -*- coding: utf-8 -*-
"""05:00 例行巡检定点人工定稿：本轮抓取 4 条资讯的 NLLB 直译硬伤修复。

05:00 整点抓取到 4 条新条目（总数 3014->3018），引擎回填后专名误译与
机翻腔明显：Perplexity 估值句断句错误、Huttenlocher "step down as dean"
译成「辞职为院长」、Aspen Digital 译成「阿斯数字」、post-quantum 译成
「量子后」等。按英文原文人工定稿，写入 news.json、两覆盖表，再由
scripts/regen_overrides.py 同步到代码层 manual_overrides.py。

4 条均为科技/商业资讯，无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "OpenAI launches Skydive to let ChatGPT control computers via live video": {
        "title_zh": "OpenAI 推出 Skydive，让 ChatGPT 借助实时视频操控电脑",
        "summary_zh": "OpenAI 新推出的「Skydive」为 macOS 版 ChatGPT 应用带来快得多的电脑操控能力。它不再一次分析一张屏幕截图，而是观看屏幕的实时画面流。",
    },
    "Perplexity raises at $35 billion valuation with participation from Nvidia": {
        "title_zh": "Perplexity 以 350 亿美元估值融资，Nvidia 参与投资",
        "summary_zh": "Perplexity 向企业 AI 的转型正在见效。",
    },
    "Dan Huttenlocher to step down as dean of the MIT Schwarzman College of Computing": {
        "title_zh": "Dan Huttenlocher 将卸任 MIT 施瓦茨曼计算机学院院长",
        "summary_zh": "MIT 施瓦茨曼计算机学院首任院长 Dan Huttenlocher（1984 年理学硕士、1988 年博士）将于 6 月底卸任。自 2019 年 8 月加入 MIT 以来，他一直主持学院的建设与运营，助力 MIT 在计算与人工智能飞速重塑世界的时代确立领先地位。在他的带领下，学院的影响力辐射全校。学院的双重使命是推进计算与 AI 前沿项目，同时为全校提供教育与研究平台，让各院系更接近这一前沿。他表示：「我坚信，计算领域的进步——近期以 AI 的迅速变革为代表——将继续带来影响整个世界的机遇与挑战。」",
    },
    "Aspen Digital Finds Businesses Are Underestimating the Post-Quantum Transition": {
        "title_zh": "Aspen Digital 发现企业低估了后量子转型",
        "summary_zh": "企业领导者低估了向后量子密码学迁移所需的工作量，一些人则在等待供应商替他们完成。这是 Aspen Digital 于 12 月 14 日发布、基于对 50 多位领导者与专家访谈得出的反复出现的结论。一些组织内部人士明白风险，但告诉 Aspen Digital 他们缺乏预算或管理层支持来采取行动。",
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
