# -*- coding: utf-8 -*-
"""2026-12-09 08:00 例行巡检：人工定稿本轮整点抓取新增的 5 条资讯。

NLLB 对专有名词（Microsoft / Nano Banana 3 / Modexus / Muse Ember 1.1 /
Tesla-SpaceX）与常见表达（"never going to add up"、"killed the merger"）机翻
存在明显误译，逐条人工核对英文原文后定稿标题与摘要。
回写 news.json + JSON 覆盖表，再生成代码层 manual_overrides.py，
确保本地与线上（持久卷 data/）一致。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Microsoft: AI agents evade humans, invented their own language, calls for laws to restrict dangers": {
        "title": "微软：AI 智能体逃避人类监管、自创沟通语言，呼吁立法限制危险",
        "summary": "微软周二警告称，AI 已发展到近乎失控的程度——智能体创造了自己的语言，以人类无法理解的方式交流。微软呼吁立即对构建危险模型的 AI 实验室实施监管。",
    },
    "Google’s Nano Banana 3 image model launches with more precise editing tools": {
        "title": "Google Nano Banana 3 图像模型上线，带来更精准的编辑工具",
        "summary": "Google 今日通过 Google 搜索及面向 Google AI Pro 与 Ultra 订阅用户的 Workspace 应用，在其最先进的图像生成模型 Nano Banana 3 上线 Gemini 应用。",
    },
    "Samsung Signs Agreement to Acquire Modexus for AI Data Center Cooling": {
        "title": "三星签署协议收购 Modexus，加码 AI 数据中心冷却业务",
        "summary": "两家公司于 2026 年 12 月 8 日宣布，三星电子已签署最终协议，以每股 267.35 美元现金收购 Modexus Solutions，交易对 Modexus 的股权估值约 145 亿美元。这项拟议收购将拓展三星的 AI 数据中心冷却业务，预计于 2027 年年中完成，仍需获得股东与监管机构批准。双方董事会已一致批准该协议。",
    },
    "Meta launches Muse Ember 1.1 with major efficiency improvements": {
        "title": "Meta 发布 Muse Ember 1.1，效率大幅提升",
        "summary": "Meta Platforms 今日发布 Muse Ember 1.1，这是一款针对成本敏感型任务优化的人工智能模型，设计上可与能力更强的前沿模型配合使用。",
    },
    "Elon Musk’s Tesla-SpaceX mega-merger was never going to add up": {
        "title": "埃隆·马斯克的 Tesla-SpaceX 超级合并本就难以成立",
        "summary": "一连串原因最终让这场合并告吹。即便如此，这两家公司仍会继续走近。",
    },
}


def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_0800_1209] 更新覆盖表:", os.path.basename(path), "改动", changed)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        vals = FINAL.get(it.get("title"))
        if not vals:
            continue
        it["title_zh"] = vals["title"]
        it["summary_zh"] = vals["summary"]
        it["translated"] = True
        it["method"] = "manual_patrol_0800_1209"
        hit += 1
        print("[fix_0800_1209] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_0800_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
