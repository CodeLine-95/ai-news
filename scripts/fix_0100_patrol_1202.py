# -*- coding: utf-8 -*-
"""01:00 巡检：定稿本轮 17 条 NLLB 机翻中的专名与术语硬伤。

本轮 01:00 整点抓取新增 17 条（2026-12-02）。机翻把 Augment / Mistral
Multimodal Embed / Anaconda / Eon / Palantir 等专名直接音译或意译，并把
「AWS Bets Formal Logic Can Keep AI Agents in Line」译成
「亚特斯拉注公式逻辑可以保持 AI 智能体在线」等语义崩坏。本脚本把人工定稿
合并进 data/ 的 JSON 覆盖表并回填 news.json，随后由
scripts/regen_overrides.py 同步到代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")
SUFFIX = ".bak.0100patrol1202"

FIXES = [
    {
        "title": "Accurate scientific data curation and citation verification with Google Antigravity",
        "title_zh": "借助 Google Antigravity 实现精准的科学数据整理与引用核验",
        "summary_zh": "全新科学文献定制能力，可将论文转化为数据集与经过核验的稿件。",
    },
    {
        "title": "AWS Previews Greenlight to Verify and Enforce AI Agent Policies",
        "title_zh": "AWS 预览 Greenlight：验证并执行 AI 智能体策略",
        "summary_zh": (
            "亚马逊云科技（AWS）于 2026 年 12 月 1 日宣布推出 AWS Greenlight 预览版，"
            "这是一项旨在为 AI 智能体起草、验证并执行策略的服务。其目标是让组织能够把更高风险的工作"
            "交由智能体处理，而不必逐步人工审批。Greenlight 接受以自然语言表述的规则，并将其转化为"
            "确定性的工具使用控制，因此一条已批准的规则每次都会产生相同的执行判定。"
        ),
    },
    {
        "title": "Augment Secures $100M In Series B Capital To Develop Augie",
        "title_zh": "Augment 完成 1 亿美元 B 轮融资，用于开发 Augie",
        "summary_zh": (
            "Augment 于 2026 年 12 月 1 日宣布完成由 Generation Investment Management 领投的 1 亿美元 B 轮融资，"
            "累计融资额达到 2.1 亿美元。这笔资金将支持 Augment 的业务增长，以及其面向供应链运营的 AI 队友"
            " Augie 的开发。现有投资方 Redpoint Ventures、8VC、Shopify Ventures、Autotech Ventures 和"
            " Socium Ventures 也参与了本轮融资。"
        ),
    },
    {
        "title": "Palantir Announces Five-Year AI Manufacturing Partnership with FIS",
        "title_zh": "Palantir 宣布与 FIS 达成五年 AI 制造合作伙伴关系",
        "summary_zh": (
            "Palantir 于 2026 年 12 月 1 日宣布与意大利药用成分制造商 FIS 达成五年合作协议，"
            "在一场聚焦研发与生产规划的训练营之后，将在其工业运营中部署 Foundry 与 AIP。"
            "FIS 全称为 F.I.S. Fabbrica Italiana Sintetici S.p.A.，由贝恩资本（Bain Capital）控股，"
            "为全球制药行业开发与生产小分子活性药物成分（API）。"
        ),
    },
    {
        "title": "AWS gives the green light for autonomous AI agents to take control",
        "title_zh": "AWS 为自主 AI 智能体接管控制权开绿灯",
        "summary_zh": (
            "预订航班、转账和处理客户服务互动等任务，如今对 AI 智能体来说已是轻车熟路，"
            "但许多企业仍对可能出现的问题心存顾虑，不敢放行让智能体做出关键决策。"
        ),
    },
    {
        "title": "AWS Continuum expands to cover software supply chains, live attacks and AI agents",
        "title_zh": "AWS Continuum 扩展至覆盖软件供应链、实时攻击与 AI 智能体",
        "summary_zh": (
            "亚马逊云科技（AWS）今日扩展了其自主安全服务 AWS Continuum，新增三项能力，"
            "分别面向软件供应链、实时攻击，以及企业如今在生产环境中运行的 AI 智能体。"
        ),
    },
    {
        "title": "AWS Bets Formal Logic Can Keep AI Agents in Line",
        "title_zh": "AWS 押注形式逻辑可约束 AI 智能体行为",
        "summary_zh": (
            "企业正争相在从客户服务到软件工程等各个环节部署 AI 智能体，但目前尚无可靠手段阻止它们行为失当。"
            "亚马逊云科技（AWS）现推出一款工具，可把开发者用日常英语表述的规则转化为数学上可验证的策略，"
            "使智能体无法违反。传统软件的行为由手写的确定性代码决定，而智能体由大语言模型（LLM）驱动，"
            "本质上是概率性的：同样的输入每次运行都可能产生不同输出，因而难以保证其行为可预测。"
            "尽管开发者已在模型外围搭建确定性框架，让智能体保持在既定轨道内，但这远非万无一失。"
            "为降低风险，企业通常严格限制智能体的行动范围，或要求人工审批关键步骤。"
        ),
    },
    {
        "title": "OpenAI and AWS expand partnership at re:Invent",
        "title_zh": "OpenAI 与 AWS 在 re:Invent 上扩大合作伙伴关系",
        "summary_zh": "OpenAI 与 AWS 正在扩大合作，帮助企业加强网络防御，并将 AI 投入生产环境。",
    },
    {
        "title": "PTC Introduces Orion as Common AI Layer for Product Data",
        "title_zh": "PTC 推出 Orion，作为产品数据的通用 AI 层",
        "summary_zh": (
            "PTC 于 2026 年 12 月 1 日在 PTC NEXT 巴塞罗那大会上发布 Orion。PTC 表示，"
            "Orion 是其首个专为解读产品信息而设计的 AI 平台，为整个软件产品组合中的智能体提供统一底座。"
            "此次发布同时推出两款新产品，并预告了 2027 年的三项重要版本。"
        ),
    },
    {
        "title": "Exclusive: AWS CEO Matt Garman reveals the next cloud platform shift: AI agents become the new customers",
        "title_zh": "独家：AWS CEO Matt Garman 揭秘下一次云平台转变——AI 智能体成为新客户",
        "summary_zh": (
            "亚马逊云科技（AWS）正在推出新一代人工智能基础设施，围绕自主智能体设计，"
            "其中包含数学验证技术，可能改变企业大规模信任与运行智能软件的方式。"
        ),
    },
    {
        "title": "Quoting Josh Dunsterville",
        "title_zh": "引述 Josh Dunsterville",
        "summary_zh": (
            "Josh Dunsterville 在回应「Cursor 现更名为 Grok Build」时写道："
            "Grok Build（前身为 Cursor，勿与早前的 Grok Build 混淆，现为 Grok Build 终端）由 SpaceXSI"
            "（前身为 SpaceXAI、再前身为 xAI，即 XAI Corp，X（前身为 Twitter）的所有者）推出，"
            "隶属于 SpaceX。标签：grok、ai、cursor。"
        ),
    },
    {
        "title": "Mistral AI Releases Mistral Multimodal Embed, a 1.2B Open Embedder",
        "title_zh": "Mistral AI 发布 Mistral Multimodal Embed：12 亿参数的开源嵌入模型",
        "summary_zh": (
            "Mistral AI 发布了代号为 Clipstral 的 Mistral Multimodal Embed。这是一个 12.4 亿参数的开放权重模型，"
            "支持图像、视频和多语言文本，三类输入统一映射到同一个共享嵌入空间。权重以 Apache 2.0 许可发布，"
            "同时提供推理代码与技术报告。对开发者而言，一个编码器即可覆盖图文搜索、文搜视频、"
            "零样本分类与去重。要点速览：规模 12.4 亿参数（视觉 4.09 亿、视频 5000 万、文本 7.83 亿），"
            "文本上下文无固定上限，输出 1024 维嵌入；可在单张 NVIDIA H100 或 H200 上运行，"
            "支持本地部署或 VPC 环境，模型卡还测试了 float32 精度的 CPU 推理，未公布最低显存要求。"
            "性能方面，该模型在开放模型中处于领先地位。"
        ),
    },
    {
        "title": "‘Get a Grip!’ David Fincher, Alanis Morissette, and Margaret Atwood Piss Off Their Fans With AI",
        "title_zh": "「醒醒吧！」大卫·芬奇、艾拉妮丝·莫莉塞特与玛格丽特·阿特伍德因使用 AI 激怒粉丝",
        "summary_zh": (
            "导演大卫·芬奇（David Fincher）与歌手艾拉妮丝·莫莉塞特（Alanis Morissette）"
            "承认使用这项争议技术后，遭到感到被背叛的粉丝们的强烈反对。"
        ),
    },
    {
        "title": "Anaconda Debuts AI SafetyCheck for Chatbots, MCP Servers and Skills",
        "title_zh": "Anaconda 推出 AI SafetyCheck，面向聊天机器人、MCP 服务器与智能体技能",
        "summary_zh": (
            "Anaconda 于 2026 年 12 月 1 日推出 AI SafetyCheck，为聊天机器人、模型上下文协议（MCP）服务器"
            "和智能体技能提供免费的自助评估。该公司初步研究发现，即便被明确要求不得提供个人理财建议，"
            "模型仍有 30% 的回答给出了禁止的建议。AI SafetyCheck 平台仅接受公开链接，"
            "位于防火墙、VPN 或登录之后的系统无法被扫描。每个扫描器对每个邮箱地址提供一次免费测试。"
        ),
    },
    {
        "title": "Eon Raises $250M in Series E Funding at $7B Post-Money Valuation",
        "title_zh": "Eon 完成 2.5 亿美元 E 轮融资，投后估值 70 亿美元",
        "summary_zh": (
            "Axios 于 2026 年 12 月 1 日报道，云数据管理与保护公司 Eon 完成 2.5 亿美元 E 轮融资，"
            "投后估值达 70 亿美元，由 Existing 投资方 Georgian 领投。红杉资本（Sequoia Capital）、"
            "Lightspeed、Greenoaks 和 Elad Gil 也继续参投。此前在 2025 年 12 月 2 日，"
            "Eon 宣布由 Elad Gil 领投的 3 亿美元 D 轮融资，估值 40 亿美元，当时累计融资额为 5 亿美元。"
        ),
    },
    {
        "title": "Google expands its tools for publishers as search traffic dries up",
        "title_zh": "搜索流量枯竭之际，Google 扩充面向出版商的工具",
        "summary_zh": "Google 正在扩展其「收藏」功能与出版商主页，同时为 AI 搜索流量提供更细致的分析。",
    },
    {
        "title": "GITEX GLOBAL turns Dubai into a rare venue where US tech giants, European providers, and Chinese rivals still overlap",
        "title_zh": "GITEX GLOBAL 让迪拜成为美欧中科技企业罕见同场的舞台",
        "summary_zh": (
            "GITEX GLOBAL 将于 12 月 7 日至 11 日在迪拜举行，汇聚超过 6000 家参展商和约 20 万名行业观众。"
            "微软、英伟达等美国巨头将与中国华为及中国机器人制造商同台展出，这种地缘政治上的共存"
            "在科技展会上已属罕见。THE DECODER 将在现场进行报道。"
        ),
    },
]


def merge(path, updates, suffix):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    shutil.copyfile(path, path + suffix)
    before = len(data)
    data.update(updates)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix] %s: %d -> %d" % (os.path.basename(path), before, len(data)))


def main():
    with open(NEWS, "r", encoding="utf-8") as f:
        news = json.load(f)
    items = news.get("items", [])
    title_updates = {}
    summary_updates = {}
    total_hits = 0
    shutil.copyfile(NEWS, NEWS + SUFFIX)

    for fix in FIXES:
        hits = [it for it in items if (it.get("title") or "").strip() == fix["title"]]
        if not hits:
            raise SystemExit("[fix] 未找到目标条目，终止: " + fix["title"])
        en = hits[0]["title"].strip()
        title_updates[en] = fix["title_zh"]
        summary_updates[en] = fix["summary_zh"]
        for it in hits:
            it["title_zh"] = fix["title_zh"]
            it["summary_zh"] = fix["summary_zh"]
            it["translated"] = True
            it["method"] = "nllb+manual"
            total_hits += 1

    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False, indent=2)
    merge(T_JSON, title_updates, SUFFIX)
    merge(S_JSON, summary_updates, SUFFIX)

    import report
    report.main()
    print("[fix] 已回填 %d 条并重建摘要报告" % total_hits)


if __name__ == "__main__":
    main()
