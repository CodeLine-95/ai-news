# -*- coding: utf-8 -*-
"""05:00 巡检：本轮后台自动净新增 5 条，逐条人工定稿。

机翻硬伤：Concept→概念、Nothing→没有什么、SpaceXAI→SpaceXAIs 哥洛斯、
观测数据→观测量量、矮行星候选天体→矮星候选人 等。
按标题前缀定位精确英文标题，规避弯/直引号差异。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 前缀 -> (定稿标题, 定稿摘要)
ZH = {
    "claude": (
        "Claude 帮助天文学家在档案中识别矮行星候选天体",
        "2026 年 12 月 8 日，Anthropic 发布了一篇报道：多伦多大学天体物理学博士生诺兰·科布利斯克"
        "（Nolan Koblischke）使用 Claude Fable 5.2，在不到五个小时内于公共望远镜档案中识别出"
        "一个初步的矮行星候选天体。该天体目前仍是候选对象，而非获得官方认定的矮行星；"
        "由 MIT 领导的团队也独立发现了同一天体，后续的档案核查与联合精化的轨道数据成为这一发现的关键。",
    ),
    "concept": (
        "Concept 融资 1800 万美元，教 AI 智能体如何成为好同事",
        "“当你想象一名员工加入公司或企业时，他们会理解公司的使命、目标，以及自己在企业中的"
        "职责范围与角色，”Kong 告诉 TechCrunch，“我们认为，这正是当今智能体所缺失的重要一环。”",
    ),
    "enron": (
        "有趣的事实：英伟达取代安然占据标普 500 指数一席",
        "对于那些忍不住把英伟达的丑闻与当年的安然丑闻相提并论的人来说，两家公司之间有一处有趣的交集。",
    ),
    "satellite": (
        "卫星研究量化 SpaceXAI Colossus 2 天然气发电厂的排放",
        "研究人员利用 NASA 卫星观测数据，量化了为 SpaceXAI 的 Colossus 2 AI 数据中心供电的"
        "专用天然气发电厂的氮氧化物排放。这项研究于 2026 年 12 月 8 日在线发表于"
        "《美国国家科学院院刊》，MIT 与 Carbon Mapper 团队称，这是首次利用卫星观测数据量化"
        "数据中心的排放，为追踪 AI 发电造成的污染提供了一种独立方法。",
    ),
    "nothing": (
        "Nothing 的 199 美元笔记耳机，是这家公司押注 AI 生产力的首款产品",
        "Nothing 表示，之所以选择耳机这一形态来承载会议记录功能，是因为人们早已习惯随身携带耳机。",
    ),
}

PREFIX = {
    "claude": "Claude Helps Astronomer",
    "concept": "Concept raises $18M",
    "enron": "Interesting fact: Nvidia",
    "satellite": "Satellite Study Quantifies",
    "nothing": "Nothing’s $199 notetaking earbuds are",  # are 版（区别于已有 is 版）
}


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    nj = os.path.join(BASE, "data", "news.json")
    data = load(nj)

    # 按前缀定位精确英文标题
    found = {}
    for it in data["items"]:
        title = it.get("title", "")
        for k, p in PREFIX.items():
            if title.startswith(p) and k not in found:
                found[k] = title

    missing = [k for k in ZH if k not in found]
    if missing:
        print("[fix0500] 未定位到标题:", missing)
        return 1

    T = {found[k]: ZH[k][0] for k in ZH}
    S = {found[k]: ZH[k][1] for k in ZH}

    tj = os.path.join(BASE, "data", "titles_override.json")
    sj = os.path.join(BASE, "data", "summaries_override.json")
    titles = load(tj)
    summaries = load(sj)
    titles.update(T)
    summaries.update(S)
    dump(tj, titles)
    dump(sj, summaries)

    fixed = 0
    for it in data["items"]:
        key = it.get("title")
        if key in T:
            it["title_zh"] = T[key]
            it["summary_zh"] = S[key]
            it["translated"] = True
            it["method"] = "manual"
            fixed += 1
    dump(nj, data)
    print("[fix0500] 定稿 %d 条；覆盖表 标题%d / 摘要%d"
          % (fixed, len(titles), len(summaries)))
    for k in ZH:
        print("  -", found[k])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
