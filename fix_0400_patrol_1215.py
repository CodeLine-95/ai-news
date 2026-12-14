# -*- coding: utf-8 -*-
"""04:00 例行巡检定点人工定稿：本轮 16 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过凌晨整点，平台 03:59 拉起服务并触发首轮抓取，11 条新增
（00:19~03:48 时段）经引擎回填后专名误译与机翻腔严重：
Skydive→"天/潜水/空"、TensorX→" TensorX 首席执行官面试系列"语义断裂、
Jodi Shelton→"Jodi Shelton"（保留尚可但句式生硬）、Zoomlogi→"姆洛基"、
Elastic→"弹性"、BlueCloud→"蓝云"、Glimpse/AutoBarista 等专名需保留、
"Meet Skydive"→"见到天"（严重误译）。遂按英文原文人工定稿，
写入 news.json、两覆盖表与代码层 manual_overrides.py。

16 条均无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Tim Grant, CEO of TensorX – Interview Series": {
        "title_zh": "TensorX 首席执行官 Tim Grant——访谈系列",
        "summary_zh": "Tim Grant 是 TensorX 的首席执行官。他的职业生涯横跨金融科技与数字资产，曾在瑞银（UBS）、R3、SIX Digital Exchange 和 Galaxy Digital Europe 任职。在担任 TensorX 执行董事长后，他转任 CEO，把为受监管市场搭建基础设施的经验带入公司的主权 AI 业务。TensorX 为部署开放权重模型的开发者与企业提供 AI 推理基础设施。",
    },
    "When AI Starts Running Parts of Your Business, Who’s Really in Control?": {
        "title_zh": "当 AI 开始接管业务的部分环节，谁才是真正掌控者？",
        "summary_zh": "我认为每位 CEO 当下都应该问自己一个问题，而出人意料的是，它与 AI 的复杂程度关系不大。如果 AI 越来越多地参与到业务的日常运营中，你还能自信地说自己掌控着局面吗？几年之前，这个问题还显得有些荒谬——当时我们用 AI 做的主要是生成内容、汇总信息，帮助人们稍稍加快工作速度。",
    },
    "Dell built the AI factory. The real battle is over who runs it": {
        "title_zh": "戴尔建好了 AI 工厂，真正的争夺战在于谁来运营它",
        "summary_zh": "今年 5 月，我在拉斯维加斯的戴尔科技世界大会上采访了戴尔科技高级产品营销副总裁 Jon Siegal，他把个人电脑形容为一台「免费的令牌生成器」。",
    },
    "SharkNinja Pilots Live Video and Voice AI for AutoBarista Setup": {
        "title_zh": "SharkNinja 试点用实时视频与语音 AI 辅助 AutoBarista 设置",
        "summary_zh": "美国部分 AutoBarista 用户将可以把智能手机摄像头对准机器，通过 Glimpse 用语音提出设置问题——Glimpse 是 SharkNinja「开箱智能体」的下一代版本，试点将于 2026 年 12 月 14 日当周启动。Salesforce 于 12 月 14 日宣布与 SharkNinja 合作该项目，相关能力已嵌入 SharkNinja 现有的移动支持助手。",
    },
    "Jim Martindale, CEO of BlueCloud – Interview Series": {
        "title_zh": "BlueCloud 首席执行官 Jim Martindale——访谈系列",
        "summary_zh": "Jim Martindale 是 BlueCloud 的首席执行官，拥有超过 25 年领导与扩展专业服务及技术咨询机构的经验。加入 BlueCloud 前，他负责 Globant 在北美的企业平台业务，并在 Navint Partners 担任 CEO 十余年，期间将业务规模扩大了十倍。",
    },
    "Meet Skydive": {
        "title_zh": "认识 Skydive",
        "summary_zh": "Skydive 让 ChatGPT 能够实时查看并操作你的 Mac。你可以用打字或语音下达指令，并在它工作时随时引导。",
    },
    "AI Adoption Is Accelerating, but Are Businesses Actually Transforming?": {
        "title_zh": "AI 采用正在加速，但企业真的在转型吗？",
        "summary_zh": "AI 从商业边缘走向主流的速度惊人。曾经只属于技术团队和早期采用者的东西，如今已成为日常工作的一部分：员工用 AI 写报告、分析信息、构思创意、自动化常规任务。采用的速度令人印象深刻，但企业领导者应该问一个更重要的问题：AI 究竟在多大程度上改变了组织的运作方式？",
    },
    "Anthropic Launches Claude-Built Home Screen Widgets in Beta": {
        "title_zh": "Anthropic 推出由 Claude 生成的桌面小组件（Beta）",
        "summary_zh": "通过 Anthropic 于 2026 年 12 月 14 日发布的测试版，Pro、Max 和 Ultra 订阅用户可以在 iPhone、iPad 和 Android 设备上用 Claude 生成个性化的桌面小组件。更新应用后，用户用日常语言描述想要的内容与视觉风格，再通过后续请求不断调整，最后把它放到其他应用旁边。该功能让 Claude 在主对话窗口之外拥有了一个持久、可定制的入口。",
    },
    "OpenAI claims ChatGPT will use your computer faster than you can with Skydive": {
        "title_zh": "OpenAI 称借助 Skydive，ChatGPT 操作电脑的速度将超过人类",
        "summary_zh": "OpenAI 正在为 ChatGPT 的 macOS 桌面应用推出重大升级，称它现在可以操控你的电脑，以「人类所需时间的一小部分」完成任务。它将这一更快的界面称为 Skydive，基于 OpenAI 新的 GPT-6.1 Terra 模型运行，可点击应用、编辑文件、在浏览器中工作，速度是此前能力的 17 倍。",
    },
    "OpenAI Rolls Out Skydive for Faster Computer Control on macOS": {
        "title_zh": "OpenAI 在 macOS 上推出 Skydive，实现更快的电脑操控",
        "summary_zh": "据 The Verge 2026 年 12 月 14 日报道，OpenAI 正在推出 Skydive——ChatGPT macOS 桌面应用的电脑控制界面，公司称其运行速度是此前电脑操作能力的 17 倍。推送范围涵盖除欧洲经济区、瑞士和英国以外的所有 Pro 用户，以及全部企业高级用户，这些账户可点击应用、编辑文件并在浏览器中工作。Skydive 基于 GPT-6.1 Terra 运行，OpenAI 称它结合了细致的视觉推理与精准的电脑操作，可完成填写表单、剪辑视频等任务。在 Skydive 中，Terra 接收屏幕的实时视频画面并直接处理语音，取代了此前依赖解析一连串桌面截图的方式，旨在提升响应速度与上下文理解能力。",
    },
    "From unsung engineers to AI powerhouses: GSA’s Jodi Shelton tells the stories behind the chips": {
        "title_zh": "从默默无闻的工程师到 AI 强者：GSA 的 Jodi Shelton 讲述芯片背后的故事",
        "summary_zh": "半导体在人工智能时代扮演着越来越重要的角色。在多年默默无闻、有时甚至吃力不讨好地连接企业生态之后，半导体公司如今成了「香饽饽」——这一转变连全球半导体联盟（GSA）联合创始人兼首席执行官 Jodi Shelton（图中）都未曾料到。",
    },
    "Apple says Siri Recap and Live Rewind won’t ship with its latest software update": {
        "title_zh": "Apple 称 Siri Recap 与 Live Rewind 不会随最新软件更新上线",
        "summary_zh": "Apple 表示，在跨应用与设备推出新的 Siri AI 工具的同时，仍在持续打磨其音频智能功能。",
    },
    "OpenAI’s Skydive offers high-speed voice-controlled computer use": {
        "title_zh": "OpenAI 的 Skydive 带来高速语音操控电脑功能",
        "summary_zh": "Skydive 让你通过语音向 OpenAI 的模型下达指令，从而操控电脑。",
    },
    "Elastic’s SPARK program bets AI will push security partners up the value chain": {
        "title_zh": "Elastic 的 SPARK 计划押注 AI 将把安全合作伙伴推向价值链上游",
        "summary_zh": "在科技新闻里，人人都爱闪亮的新玩具，合作伙伴计划的调整很少成为头条，但它们恰恰是判断一家厂商增长预期来自何处的最可靠信号之一。",
    },
    "Zoomlogi Raises $28 Million to Keep Critical Medical Shipments on Track": {
        "title_zh": "Zoomlogi 融资 2800 万美元，保障关键医疗物资运输不脱轨",
        "summary_zh": "一批基因疗法药物原本计划空运。当飓风威胁航线时，物流团队在航班取消前改用地面快递。药物虽尚未启运，但一个本可能来不及做出的决定已经下达。这正是 Zoomlogi 希望变成常态的干预。这家旧金山初创公司于 12 月 10 日结束隐身状态，完成种子轮与 A 轮共计 2800 万美元融资。",
    },
    "OpenAI is folding ChatGPT's \"Work\" agent mode into regular chat": {
        "title_zh": "OpenAI 正把 ChatGPT 的「工作」智能体模式并入常规对话",
        "summary_zh": "OpenAI 取消了独立的「工作」模式，把更强大的智能体功能直接引入常规 ChatGPT 对话。面对复杂任务，ChatGPT 会自动切换到更高的推理层级，或建议使用更高推理层级。ChatGPT 与 Codex 现在共享同一份 token 额度。「即时」模式下的纯文本对话仍然不限量，但更高的推理层级会消耗共享额度。",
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
