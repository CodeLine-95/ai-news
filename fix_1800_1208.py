# -*- coding: utf-8 -*-
"""2026-12-08 18:00 例行巡检：人工定稿本轮新增 4 条机翻硬伤译文。

18:00 整点抓取新增 4 条（总计 3104），NLLB-200 机翻硬伤：

1) 'Samsung Electronics Says US Data Center Cooling Deal Is Not Final'
   （Unite.AI, 17:06）
   - Samsung Electronics 应译为「三星电子」，不宜保留英文品牌名；
   - "nothing had been finalized" 误译为「没有最终的报道」，应为「尚未敲定任何事项」。

2) 'Reflexivity Raises $52M Series C to Scale AI Investment Research'
   （Unite.AI, 17:14）
   - 公司名 Reflexivity 被意译为「反弹性」；
   - Series C 误译为「C 系列」，应为「C 轮融资」。

3) 'Amazon API Gateway Adds API Portal to Discover APIs and AI Endpoints'
   （InfoQ AI, 17:14）
   - "AI endpoints" 误译为「AI 终点」，应为「AI 端点」；
   - 摘要中 API Portal 被重复译为「API 门户端」，语句不通。

4) 'Article: Dependable Decisions from Probabilistic Components: Distributional Guarantees and Sealed Decision Manifests'
   （InfoQ AI, 17:30）
   - Distributional Guarantees 误译为「分销保证」，应为「分布保证」；
   - Sealed Decision Manifests 误译为「密封的决策宣言」，应为「密封决策清单」；
   - deterministic guardrails 误译为「确定性护」，应为「确定性护栏」。

处理：写入人工定稿标题 + 摘要覆盖表，回写 news.json，重新生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Samsung Electronics Says US Data Center Cooling Deal Is Not Final": {
        "title": "三星电子称收购美国数据中心冷却公司的交易尚未最终敲定",
        "summary": (
            "三星电子在 2026 年 12 月 7 日提交给韩国交易所的监管文件中表示，"
            "有关其处于收购一家美国数据中心冷却公司最后阶段的报道，目前尚未敲定任何事项，"
            "并将在具体细节确定后或一个月内提交更新。该回应使外界报道的交易仍未获确认。"
            "文件列出 2027 年 1 月 6 日为计划重新披露的日期。"
        ),
    },
    "Reflexivity Raises $52M Series C to Scale AI Investment Research": {
        "title": "Reflexivity 完成 5200 万美元 C 轮融资，用于扩大 AI 投资研究规模",
        "summary": (
            "该公司在其 2026 年 12 月 8 日的融资公告中表示，Reflexivity "
            "在由 LSEG 领投的 C 轮融资中筹集了 5200 万美元。"
            "这笔资金将用于支持产品开发，以及面向金融机构扩大其 AI 投资研究工具的规模。"
            "本轮融资有现有投资者继续参与，并建立在 Reflexivity 与 LSEG 既有合作的基础之上。"
        ),
    },
    "Amazon API Gateway Adds API Portal to Discover APIs and AI Endpoints": {
        "title": "Amazon API Gateway 新增 API 门户，用于发现 API 与 AI 端点",
        "summary": (
            "AWS 在 Amazon API Gateway 中推出 API 门户，可为 API Gateway、"
            "应用负载均衡器和 CloudFront 背后的 API 建立全组织范围的清单，"
            "并从中标识 MCP、A2A 与 LLM 端点。新的 AWS WAF API Security 与 "
            "AI Security 规则组为其发现的端点提供保护。"
        ),
    },
    "Article: Dependable Decisions from Probabilistic Components: Distributional Guarantees and Sealed Decision Manifests": {
        "title": "文章：由概率组件构建可靠决策——分布保证与密封决策清单",
        "summary": (
            "概率式 AI 模型打破了传统的确定性契约——相同的输入重复执行可能产生不同结果，"
            "使缺陷无法复现。这份架构蓝图向工程负责人展示如何用确定性护栏包裹模型、"
            "落实分布保证，并输出带内容寻址的密封决策清单，"
            "从而支持可审计、满足欧盟《AI 法案》要求的生产工作流。"
        ),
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
        print("[fix_1800_1208] 已更新覆盖表:", os.path.basename(path), "改动", changed, "条")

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
        it["method"] = "manual"
        hit += 1
        print("[fix_1800_1208] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1800_1208] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
