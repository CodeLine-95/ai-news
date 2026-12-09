# -*- coding: utf-8 -*-
"""02:00 例行巡检修复：整点抓取入库的 16 条新资讯 NLLB 机翻硬伤人工定稿。

硬伤类型（实测）：
- 专名误译：LiteLLM→莱特 LLM、Fujitsu→富士图、Anthropic→人类、
  Reflection Robotics→反射机器人公司、NextSilicon→下一个 Silicon、
  Meta's Muse→Meta's Muse（残留英文）、Spyne→斯派恩 等
- 语义崩坏：ChatGPT 榜单「was followed by」被译成「被…所关注」、
  Epoch AI→「人工智能时代」、vibe coding→「氛围编码」尚可但不统一
- 病句：Gemini 标题「接近人类在地球上的游牧者实践收益」

覆盖三层（与历史巡检一致）：
1) data/news.json 内条目直接回填（立即生效）
2) data/titles_override.json / data/summaries_override.json（持久卷 JSON 层）
3) scripts/regen_overrides.py 同步到 manual_overrides.py（代码层，随发布生效）
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

# (英文原标题唯一片段, 定稿标题, 定稿摘要)
FIXES = [
    (
        "Gemini 4 Carbon nears human practice gains",
        "Gemini 4 Carbon 在《Earthborne Rangers》上的练习收益接近人类水平",
        "据 Epoch AI 称，AI 模型首次通过练习实现显著进步：Gemini 4 Carbon 在桌游《Earthborne Rangers》中经过八轮练习后多完成 7.2 个目标，达到人类学习收益的 80%。不过，该测试衡量的是累积的事实性知识，而非真正的游戏技巧。",
    ),
    (
        "As Google launches its AI agent",
        "Google 推出 AI 智能体「Minis」之际，Meta 的 Muse 登陆 Messenger",
        "Meta 的 Muse 现已在 Messenger 应用及 Facebook 内的 Messenger 中上线。",
    ),
    (
        "ChatGPT is once again Apple",
        "ChatGPT 再度成为美国苹果 App Store 下载量最高的免费 iPhone 应用",
        "紧随 ChatGPT 之后的是 Google Gemini、TikTok、WhatsApp、Google、Threads、YouTube、Instagram、Gmail 和 CapCut。",
    ),
    (
        "Founder who sold Fig to Amazon",
        "曾将 Fig 出售给亚马逊的创始人融资 4100 万美元，将「氛围编程」带入企业",
        "由 General Catalyst 和 a16z 支持的 Hercules 旨在帮助企业用 AI 生成的定制应用取代现成软件。",
    ),
    (
        "LiteLLM raises $24.7M",
        "LiteLLM 融资 2470 万美元，帮助企业管控 AI 访问与支出",
        "LiteLLM 是一款广受欢迎的开源网关与代理，位于生产应用与 AI 模型之间。该公司周二宣布完成由 Kleiner Perkins 领投的 2470 万美元早期融资。First Harmonic、Y Combinator、Gravity Fund 与 Pioneer Fund 也参与了这轮 A 轮融资。",
    ),
    (
        "Reflection Robotics launches with new model",
        "Reflection Robotics 正式亮相，推出新模型革新电子制造",
        "总部位于西雅图的机器人初创公司 Reflection Robotics Inc. 今日正式亮相，发布了一款精密制造机器人基础模型，可在一天内学会新工作流，而非数月。公司还宣布已于 7 月完成 1200 万美元种子轮融资，由 Cota Capital 与 Fusion Fund 联合领投，用于推动研发。",
    ),
    (
        "ElevenLabs Details ElevenAI",
        "ElevenLabs 详解 ElevenAI 桌面应用与企业管控功能",
        "ElevenLabs 详细介绍了其早期体验桌面应用 ElevenAI 如何将会议与口述语音转化为笔记，供获准的 AI 工具检索，为团队提供可跟进工作的共享记录。这份 2026 年 12 月 9 日的产品公告列出了本地存储与企业管控功能，随附文档则说明了 Mac 配置要求与团队分批开放的安排。",
    ),
    (
        "Sanjay Varnwal, Co-Founder and CEO of Spyne",
        "Spyne 联合创始人兼 CEO Sanjay Varnwal 访谈",
        "Sanjay Varnwal 是 Spyne 的联合创始人兼 CEO，正在为汽车零售业打造 AI 工具。他拥有超过 15 年技术产品开发经验，曾在 Amazon、OYO 与 Yatra 任职，专注于打通车辆展示、客户互动与经销商运营。Spyne 为经销商开发 AI 驱动的视觉营销与对话工具。",
    ),
    (
        "Cirrascale to Host 72",
        "Cirrascale 将为一家私有 AI 与 HPC 客户托管 72 块 NextSilicon 加速器",
        "美国一座 Cirrascale 设施预计将在 2027 年上半年上线托管式 Maverick-2 系统。",
    ),
    (
        "Fujitsu Develops Physical AI",
        "富士通开发实体 AI 平台，协调多台机器人",
        "富士通开发了 Fujitsu Kozuchi Physical OS V1.0，这是一个用于在人与机器人共享的工作场所中协调多台机器人、并阻止网络攻击引发危险物理动作的平台。该系统采用实体 AI——即分析物理世界并将理解转化为行动的 AI——覆盖任务规划、机器人控制与安全。富士通于 2026 年 12 月 9 日发布 V1.0，并计划与日本及海外的合作伙伴和客户开展实地验证。",
    ),
    (
        "Anthropic Adds Microsoft Purview",
        "Anthropic 为 Claude Enterprise 新增 Microsoft Purview 标签拦截",
        "Anthropic 已向 Claude Enterprise 全面开放 Microsoft Purview 敏感度标签拦截功能，管理员可阻止 Claude 通过 Microsoft 365 连接器与 Office 插件处理指定的机密文件和邮件。2026 年 12 月 9 日的公告还引入了上传检查测试版、合规 API 标签报告，以及 Claude 安全中心的正式上线。",
    ),
    (
        "AI Appears in Half of Popular",
        "Hack The Box 研究：半数热门新攻防安全项目出现 AI 身影",
        "Hack The Box 发现，在其 2026 年归类的热门新攻防安全项目中，50.8% 用到了 AI。该发现衡量的是研究与工具，而非攻击行为。",
    ),
    (
        "AI-Blox Picks Axelera",
        "AI-Blox 选用 Axelera 的 Metis 芯片打造新边缘系统",
        "AI-Blox 将把 Axelera 的 Metis 加速器集成到摄像头与边缘系统的主板上，并计划在 CES 2027 进行联合演示。",
    ),
    (
        "Google DeepMind Funds Fellowship",
        "Google DeepMind 资助研究基金，为癌症研究打造 AI 工具",
        "Google DeepMind 正在资助一项为期三年的独立博士后研究基金，帮助癌症研究人员打通分散的基因组学、影像与实验室数据，并围绕这些数据构建 AI 工具。该职位于 2026 年 12 月 9 日宣布，将设在英国癌症研究中心（Cancer Research UK）苏格兰研究所，更多基金与申请细节预计将于新年公布。这项「Google DeepMind AI 与癌症研究基金」由 CRUK 与格拉斯哥大学提供支持。",
    ),
    (
        "Black Forest Labs Adds FLUX 3.1 Video",
        "Black Forest Labs 推出 FLUX 3.1 Video，支持多输入视频片段创作",
        "Black Forest Labs 发布了 FLUX 3.1 Video，让开发者与创意团队可通过一个同时引用图像、视频片段和音频的请求，生成带同步音效的短视频。BFL 表示，该模型专为在用户切换镜头、场景或运动时保持人物与产品的一致性而设计。该模型于 2026 年 12 月 9 日通过 BFL API 正式开放，并可在 FLUX Studio 中试用。",
    ),
    (
        "AirPods Assembly Success Rose",
        "Skild AI 测试中 AirPods 装配成功率从 64% 提升至 92%",
        "Skild AI 在 2026 年 12 月 9 日发布的研究报告中称，双臂 AirPods 装配的成功率从基于演示训练的行为克隆策略的 64%，提升至在线强化学习后的 92%。FlowDPG 实验还改善了有人干扰任务时的恢复能力，展示了部署经验如何弥补录制演示中缺失的场景。实验证据仍限于两个机器人平台上的两项任务。",
    ),
]


def main():
    npath = os.path.join(DATA, "news.json")
    tpath = os.path.join(DATA, "titles_override.json")
    spath = os.path.join(DATA, "summaries_override.json")

    db = json.load(open(npath, encoding="utf-8"))
    items = db["items"] if isinstance(db, dict) else db
    tov = json.load(open(tpath, encoding="utf-8")) if os.path.exists(tpath) else {}
    sov = json.load(open(spath, encoding="utf-8")) if os.path.exists(spath) else {}

    changed = 0
    for frag, title_zh, summary_zh in FIXES:
        hit = None
        for it in items:
            if frag in (it.get("title") or ""):
                hit = it
                break
        if hit is None:
            print("MISS:", frag)
            continue
        en = (hit.get("title") or "").strip()
        hit["title_zh"] = title_zh
        hit["summary_zh"] = summary_zh
        hit["translated"] = True
        hit["method"] = "nllb+manual"
        tov[en] = title_zh
        sov[en] = summary_zh
        changed += 1
        print("fixed:", hit.get("date"), hit.get("time"), en[:60])

    with open(npath, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(tov, f, ensure_ascii=False, indent=2)
    with open(spath, "w", encoding="utf-8") as f:
        json.dump(sov, f, ensure_ascii=False, indent=2)

    print("changed:", changed, "/", len(FIXES))
    print("title overrides:", len(tov), "summary overrides:", len(sov))


if __name__ == "__main__":
    main()
