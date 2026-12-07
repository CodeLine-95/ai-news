# -*- coding: utf-8 -*-
"""2026-12-07 19:00 例行巡检：补跑本轮新增 1 条 NLLB 机翻硬伤人工定稿。

流程：把人工定稿写入 titles_override.json / summaries_override.json（持久权威表），
再直接回填到 data/news.json 当前条目，保证数据文件与覆盖表一致。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "DatologyAI Raises $100M Series B at $1B Valuation to Fund AI Expansion":
        "DatologyAI 完成 1 亿美元 B 轮融资，估值达 10 亿美元，助力 AI 业务扩张",
    "How Developers Can Keep Consumer AI Free":
        "开发者如何维持面向消费者的 AI 服务免费",
}

SUMMARY_FIX = {
    "DatologyAI Raises $100M Series B at $1B Valuation to Fund AI Expansion":
        "据路透社 2026 年 12 月 7 日报道，数据治理初创公司 DatologyAI 完成 1 亿美元 B 轮融资，估值达 10 亿美元，押注企业构建自主掌控的 AI 模型。公司将以新资金扩充算力、招聘人员，并将业务拓展至视频、音频与机器人领域。本轮融资由 Bain Capital Ventures 与 New Enterprise Associates 共同领投。",
    "How Developers Can Keep Consumer AI Free":
        "AI 让构建应用变得前所未有地容易，为新一代开发者打开了大门。Menlo Ventures 2026 年研究显示，近三分之一的美国成年人如今在编写代码或构建应用，较上年增长 19%。然而，尽管开发 AI 应用越来越简单，围绕它建立可持续的商业模式却并非易事。多年来，开发者一直沿用同一套熟悉的策略：先扩大用户规模，日后再思考如何变现。",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("定稿并回填条目:", applied)
    print("覆盖表 titles/summaries:", len(titles), len(summaries))


if __name__ == "__main__":
    main()
