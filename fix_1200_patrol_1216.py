# -*- coding: utf-8 -*-
"""12:00 例行巡检定点人工定稿：本轮补抓新增条目的 NLLB 直译硬伤修复。

沙箱休眠跨过 09/10/11 点整点调度；12:00 巡检随平台拉起 main.py 触发
首轮抓取，本轮净增 6 条（08:43~10:15 时段）。引擎就绪后已用 NLLB
回填译文，但专名误译与机翻腔明显（Anthropic→"人类"、Goodfire→"广告
公司"、Alibaba 语序错乱、Base Labs→"基层实验室"、NAVER Bird→"鸟"、
Aurascape nabs→"将获得"），遂按英文原文人工定稿，写入 news.json、
两覆盖表，并由 scripts/regen_overrides.py 同步到代码层覆盖表。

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
    "Goodfire bags $200M in funding to help frontier labs understand their AI model's behavior": {
        "title_zh": "Goodfire 完成 2 亿美元融资，帮助前沿实验室理解其 AI 模型行为",
        "summary_zh": "通过逆向工程大语言模型、解释其运作方式来推进 AI 安全的初创公司 Goodfire AI Inc. 今日表示，已完成 2 亿美元 C 轮融资。Goodfire 致力于帮助前沿实验室理解并控制其 AI 模型的行为。",
    },
    "NAVER Launches Bird Personal AI Agent for Shopping and Bookings": {
        "title_zh": "NAVER 推出个人 AI 智能体 Bird，支持购物与预订",
        "summary_zh": "NAVER 推出个人 AI 智能体应用 Bird，可比较购物价格、安排预订并管理其消费服务中的行程，现已登陆 Google Play 与 Apple App Store。使用限于 19 岁及以上的 NAVER 会员，需通过实名与手机验证，并将通过好友邀请逐步扩大开放范围。",
    },
    "Alibaba Open-Sources OpenGuardrail, an Evidence Gate for AI Agents": {
        "title_zh": "阿里巴巴开源 OpenGuardrail：为 AI 智能体设置「证据闸门」",
        "summary_zh": "阿里巴巴开源了 OpenGuardrail——一项可拦截 AI 智能体高风险操作、可自托管的服务。OpenGuardrail 采用 Apache 2.0 许可，将提交的证据转化为「允许」或「拒绝」的决策，执行工具在删除文件、修改数据库或继续推广之前会先检查该决策。阿里团队表示，其内部已用该工具审核首批生产推广，公开代码目前处于开发预览阶段。",
    },
    "Anthropic Links AI to Productivity Growth, Not Pay or Unemployment": {
        "title_zh": "Anthropic：AI 关联的是生产率增长，而非薪酬或失业",
        "summary_zh": "Anthropic 谨慎估计，自 2025 年以来 AI 每年为美国劳动生产率增长贡献 0.3 至 1 个百分点，但未发现 AI 高暴露岗位在相对失业率或薪酬趋势上出现明显变化。这份于 2026 年 12 月 15 日发布的经济指数报告结合了公共经济数据、Claude 使用量与用户调查；其生产率区间为指示性估计，而非严格的因果测量，分析覆盖 63 个行业至 2026 年第二季度。",
    },
    "Base Labs Releases Nibbling: Inkling 2 Small With 35% Fewer Output Tokens": {
        "title_zh": "Base Labs 发布 Nibbling：Inkling 2 Small 输出 token 减少 35%",
        "summary_zh": "Baseten 旗下研究部门 Base Labs 发布了 Nibbling。该模型是 Thinking Machines 的 Inkling 2 Small 经过后训练的版本，目标是效率而非刷新准确率纪录。在 15 个公开基准上，Nibbling 与其基准模型得分为 44.5 比 45.0，输出 token 减少 35%。模型总参数 594B、活跃参数 17B，在 262,144 个上下文 token 上训练。",
    },
    "Aurascape nabs $55M to secure enterprise AI applications": {
        "title_zh": "Aurascape 获 5500 万美元融资，用于保护企业 AI 应用",
        "summary_zh": "AI 安全初创公司 Aurascape Inc. 今日宣布完成 5500 万美元融资，由 Seligman Ventures 与 Mayfield 领投，Menlo Ventures、Celesta 与 CrossPoint Capital 参投。这是该公司继去年 4 月获得 5000 万美元后的又一轮 B 轮融资。",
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
