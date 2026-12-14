# -*- coding: utf-8 -*-
"""06:00 例行巡检定点人工定稿：本轮补抓 1 条资讯的 NLLB 直译硬伤修复。

平台于 06:00 沙箱恢复后拉起服务，调度器补抓到 1 条（05:14 时段，
3013->3014，经 31 天窗口裁剪后净 3015）。引擎已用 NLLB 回填译文，
但专名与术语硬伤明显：Battery Ventures（风投公司名）被译成「电池投资公司」、
cloud backlog（云订单积压）被译成「云计算后勤额」，遂按英文原文人工定稿，
写入 news.json、两覆盖表与代码层 manual_overrides.py。

该条无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Battery Ventures Puts Cloud Backlog at $1.8 Trillion as AI Spending Climbs": {
        "title_zh": "Battery Ventures 报告：AI 支出攀升，云订单积压达 1.8 万亿美元",
        "summary_zh": "根据 Battery Ventures《2026 年 AI 现状》报告，截至 9 月底，亚马逊、微软和谷歌仍有约 1.8 万亿美元的合同收入待确认，尽管这三家公司在此前 12 个月已投入 5260 亿美元资本支出。这些承诺给了云服务商继续建设的理由，但也意味着在新产能所支撑的服务转化为收入之前，这些公司要先行承担新增产能的很大一部分成本。",
    },
    # 以下 3 条为历史遗留的严重误译（"迷性"=Perplexity、"发射器器/乐队演唱器"=Orchestrator），
    # 本轮质量扫描命中，一并人工定稿。
    "Perplexity Launches Orchestrator API for Failover and Model Routing": {
        "title_zh": "Perplexity 推出 Orchestrator API，支持故障转移与模型路由",
        "summary_zh": "Perplexity 已推出 Perplexity Orchestrator API，为闭源与开放模型提供统一端点。它依据可用性、容量和延迟选择服务提供商，并通过单一账户统一付费，开发者因此减少集成工作、只收到一张账单。Perplexity Orchestrator API 是一个托管推理网关，在单一基础 URL 之后服务众多模型，覆盖 OpenAI 等主流提供方。",
    },
    "Perplexity Launches Orchestrator API With Same-Model Failover": {
        "title_zh": "Perplexity 推出支持同模型故障转移的 Orchestrator API",
        "summary_zh": "Perplexity 于 2026 年 11 月 17 日推出 Orchestrator——一个用于访问其推理基础设施上托管的专有模型与开放权重模型的 API。它提供统一计费、同模型供应商故障转移，以及预览版的可选自动模型路由。路由将两项决策分离：选定模型后，提供商路由会依据观测到的错误率、容量和延迟在各部署之间分配流量。",
    },
    "Perplexity Launches Multiagent to Coordinate Frontier AI Models": {
        "title_zh": "Perplexity 推出 Multiagent，协调多个前沿 AI 模型",
        "summary_zh": "2026 年 11 月 17 日，Perplexity 公司推出 Multiagent，这是其计算机智能体平台的新能力：主智能体可将多达 16 个支持智能体分配到数个前沿模型上，分析复杂任务、共享证据并交叉核验彼此的工作，最终给出单一回答。这一新层位于 Ultra 之上，改变了计算机智能体团队内部的信息流动方式。",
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
