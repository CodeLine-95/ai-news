# -*- coding: utf-8 -*-
"""2026-12-09 13:00 例行巡检：人工定稿本轮整点抓取新增的 2 条资讯。

NLLB 把 "nitrogen oxide (NOx)" 误译为「氧化排放量」、把
"Proceedings of the National Academy of Sciences" 错译为「国家科学院工作」，
并有「卫星观测量量」等语义崩坏；另一条专有名词（Leinweber）前后译名不一致。
逐条核对英文原文后定稿标题与摘要，回写 news.json + JSON 覆盖表，
再由 scripts/regen_overrides.py 固化到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Data centers can produce pollution that is detectable from space, MIT study finds": {
        "title": "MIT 研究：数据中心产生的污染可从太空探测到",
        "summary": "一些人工智能数据中心的耗电量相当于一座小城市。这类设施可容纳数万台昼夜运转的计算机，供电与冷却需要消耗巨额电力。许多数据中心由天然气涡轮机供电，若缺乏排放控制，它们可能成为严重的空气污染来源。如今，MIT 航空航天工程师发现，美国最大的 AI 数据中心之一产生的空气污染可从太空探测到。研究人员表示，这是科学家首次利用卫星观测数据量化一座数据中心的排放。在这项发表于《美国国家科学院院刊》（PNAS）的研究中，团队利用卫星数据估算了 SpaceX Colossus 2 数据中心场址及其周边的氮氧化物（NOx）排放。",
    },
    "MIT hosts first annual gathering of Leinweber Physics Postdoctoral Fellows to discuss the future of physics": {
        "title": "MIT 举办首届莱因贝尔物理学博士后年度聚会，探讨物理学的未来",
        "summary": "来自全国九所莱因贝尔研究所的博士后于 10 月 21 日至 23 日齐聚 MIT，出席本届莱因贝尔物理学博士后研究员的首次年度会议。在三天时间里，20 位莱因贝尔研究员分享想法、探讨彼此的研究，并开始建立有望发展为未来合作的联系。会议报告主题涵盖从塑造地球的暗物质到黑洞中的量子引力、弦理论等。成为莱因贝尔物理学研究员意味着融入一个联系紧密的研究者网络；此次会议旨在激活这些初生的联系，把来自全国网络的早期职业理论物理学家汇聚一堂。",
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
        print("[fix_1300_1209] 更新覆盖表:", os.path.basename(path), "改动", changed)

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
        it["method"] = "manual_patrol_1300_1209"
        hit += 1
        print("[fix_1300_1209] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1300_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
