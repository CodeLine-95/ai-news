# -*- coding: utf-8 -*-
"""21:00 例行巡检定点人工定稿：本轮补抓 15 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过 21:00 整点调度，进程 21:01 被平台拉起后首轮补抓
15 条（20:00~21:00 时段，总数 3044->3057，滚动清理 2 条最旧）。
引擎就绪后已用 NLLB 回填译文，但专名误译与机翻腔严重（Instinct→
"本能"、Genmo→"基因/基诺"、Nvidia→"诺维迪亚"、Neuralwatt→"尼乌拉瓦特"、
364 天账期→"付费"、OpenAI 标题漏译等），遂按英文原文人工定稿，
写入 news.json、两覆盖表，再经 regen_overrides.py 同步代码层。

15 条均为科技/商业资讯，无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Exclusive: Creatio enlists AI agents to accelerate enterprise software implementations": {
        "title_zh": "独家：Creatio 引入 AI 智能体，加速企业软件实施",
        "summary_zh": "Creatio Inc. 是一家基于低代码／无代码开发理念打造客户关系管理与工作流自动化平台的厂商，该公司今日推出一组人工智能智能体，旨在自动化企业软件实施过程中的大部分工作。",
    },
    "Chinese Startup Builds AI Micro-Models for 2G Phones, Small Robots": {
        "title_zh": "中国初创公司打造 AI 微型模型，面向 2G 手机与小型机器人",
        "summary_zh": "据移动通信行业组织 GSM 协会估算，2025 年仍有 34 亿人无法使用移动互联网。其中许多人生活在低收入国家，在那里，一部入门级手机的花费可能高达某些人月收入的 44%。斯坦福大学工程学院副院长 Thomas Kenny 表示，对这些人而言，首个能运行 AI 模型的设备不会是售价 1000 美元的手机——用药提醒、导航之类的大多数日常任务并不需要大型 AI 模型，廉价而有限的硬件即可胜任。有限的计算资源同样能成就非凡之事。Kenny 以月球为例：1969 年将宇航员送上月球并安全返回的阿波罗制导计算机，内存仅有几十千字节。他说：「只要肯努力，有限的资源也能完成惊人的事情。」",
    },
    "NVIDIA Gave Amazon 364 Days to Pay for AI GPUs, FT Reports": {
        "title_zh": "据 FT 报道，英伟达给予亚马逊 364 天账期支付 AI GPU 款项",
        "summary_zh": "据《金融时报》2026 年 12 月 15 日报道（路透社转载），援引多位知情人士消息，亚马逊依据 2026 年初签署的一份合同，获得长达 364 天的账期，以支付价值数百亿美元的英伟达最先进 AI GPU。根据另一项安排，Meta 获得了 90 天账期。FT 表示，这些合同仍允许英伟达将芯片销售计入 2026 日历年营收，尽管相应的现金回款被延后。",
    },
    "UK’s CMA orders WhatsApp to allow other AI agents after it blocked Instinct": {
        "title_zh": "英国 CMA 要求 WhatsApp 允许其他 AI 智能体，此前其封禁了 Instinct",
        "summary_zh": "英国竞争与市场管理局（CMA）表示，在调查持续期间，Meta 必须允许竞争者的智能体进入 WhatsApp。",
    },
    "Why Hiring Can’t Fix the Enterprise AI Deployment Problem": {
        "title_zh": "为何招聘无法解决企业 AI 部署难题",
        "summary_zh": "我在 NAW 工作的 14 年间，常与分销行业高管坐在会议室里，听他们谈论技术。无论公司规模大小、处于中型市场还是大型企业，总会有人向我提起那套没能坚持用下去的系统。他们通常买的是为另一个行业打造的东西，比如为软件销售设计的 CRM、为零售配置的仓储平台，或是为制造商设计的定价引擎。",
    },
    "Genmo Introduces Mochi 2: A 45B World Model for Robot Control": {
        "title_zh": "Genmo 推出 Mochi 2：面向机器人控制的 450 亿参数世界模型",
        "summary_zh": "Genmo 推出了 Mochi 2——一个 450 亿参数的世界模型，既能模拟机器人，也能对其进行控制。Mochi 2 从 70 多个人类与机器人形态的视频中学习。对开发者而言，这意味着单一主干模型就能预判机器人的未来状态并据此行动。Genmo 报告称，该模型实现了对双臂机器人和人形机器人的零样本控制。要点：450 亿总参数，采用稀疏混合专家架构；可在 1 块英伟达 B200 上实现实时流水线控制，或用 4 块 B200 降低延迟。性能方面：在 MolmoSpaces 上得分 59.6%，在 Genmo 自测对比中端到端成绩居首；最佳成绩为 Close-v1 套件的 93.1%，最差为 Pick-and-Place-NextTo-v2 的 34.6%，在 9 个套件中垫底。最大亮点：新任务无需特定任务机器人数据即可运行。",
    },
    "Neuralwatt Raises $7M Seed to Expand AI Power Software Deployment": {
        "title_zh": "Neuralwatt 融资 700 万美元种子轮，扩大 AI 电力软件部署",
        "summary_zh": "Neuralwatt 已完成 700 万美元种子轮融资，将其 AI 能源优化软件从试点验证推向企业部署，旨在帮助数据中心在现有电力供应下运行更多计算负载。这家总部位于西雅图的公司于 2026 年 12 月 15 日宣布本轮融资，称这笔资金将用于扩充其工程与部署团队。",
    },
    "Claude now lets you create widgets on iOS and Android": {
        "title_zh": "Claude 现支持在 iOS 和 Android 上创建小组件",
        "summary_zh": "Claude 现在支持用户为 iOS 和 Android 设备创建自定义小组件——本质上是运行在设备上的迷你应用，无需提交到应用商店。",
    },
    "RADCOM Extends Neura’s AI Root Cause Analysis to Packet Level": {
        "title_zh": "RADCOM 将 Neura 的 AI 根因分析扩展至数据包级别",
        "summary_zh": "电信运营商可为 RADCOM Neura 增添自动化根因分析能力，AI 智能体可将调查从告警和关键性能指标（KPI）深入到用户记录与单个数据包。RADCOM 于 2026 年 12 月 15 日表示，这一名为「自动化端到端根因分析（RCA）」的可选模块即日起可用，每次调查都会给出可解释的原因及建议的处置措施。",
    },
    "Claude's new widgets hint at a future where you prompt your own phone OS": {
        "title_zh": "Claude 的新小组件预示了一个用提示词定制手机操作系统的未来",
        "summary_zh": "Anthropic 的 Claude 应用现在可以将文本提示词转化为适用于 iPhone、iPad 或 Android 的自定义主屏幕小组件。",
    },
    "Nvidia halts shipments of four US-compliant AI chips to China": {
        "title_zh": "英伟达停止向中国发运四款符合美国规定的 AI 芯片",
        "summary_zh": "尽管这些芯片符合美国出口规定，英伟达仍已停止向中国发运若干款 AI 芯片。",
    },
    "OpenAI Pitches US AI Agency and Companion International Body": {
        "title_zh": "OpenAI 提议设立美国 AI 机构及配套国际机构",
        "summary_zh": "据 Axios 于 2026 年 12 月 15 日报道，OpenAI 首席执行官 Sam Altman 与总裁 Greg Brockman 计划当天在华盛顿向国会和特朗普政府提议，创建一个专注人工智能的联邦机构，并配套设立一个国际机构。其拟议权力包括能力限制、安全检查点与检查权；该架构仍在考虑之中，尚未成立任何机构。",
    },
    "Physical AI at the Edge: Less Model, More Trust": {
        "title_zh": "边缘侧的物理 AI：模型更小，信任更多",
        "summary_zh": "关于视觉与 AI 在物理操作中的应用，已有大量讨论。如果你已在商用车上安装了摄像头，那么你就已经跨过了物理 AI 部署中最难的一道门槛。传感器装上车后，剩下的便是鲜少被谈及的工程挑战——利用该传感器的数据，在边缘侧可靠、低成本且诚实地进行推理。",
    },
    "Neuralwatt says it can double inference capacity without new power plants — here’s how": {
        "title_zh": "Neuralwatt 称无需新建发电厂即可将推理容量翻倍——这是如何做到的",
        "summary_zh": "Neuralwatt 开发了一套软件，据称能让当今的数据中心在不增加电力需求的情况下，处理两倍的推理负载。",
    },
    "In 2026, AI entertainment was still too sloppy for its own good": {
        "title_zh": "2026 年，AI 娱乐仍因粗制滥造而难成大器",
        "summary_zh": "去年，关于生成式 AI 将如何改变好莱坞的讨论，远远多于用这项技术实际制作的影视作品。但在 2026 年，多家不同的制片厂和科技公司发布了一批项目，展示了当今 AI 在银幕上的能力。尽管其中许多作品让人再次见识到生成式「艺术」有多糟糕，但也有少数精品展示了这项技术如何能用来创造超越平庸粗制之物。虽然它们都不太可能在今年的颁奖季掀起波澜，但每一个都像是娱乐行业正在变革的标志。",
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
