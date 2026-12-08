# -*- coding: utf-8 -*-
"""02 点巡检：定稿本轮（2026-12-09 02:00）整点抓取新增的 20 条机翻硬伤。

本轮新增 20 条，NLLB 机翻存在专名误译（Nano Banana 3 → 纳诺香/纳米香/香 3、
Pinecone → 松、Niantic → 尼安斯、Pokémon Go → 波克门戈、Ex-Apple → 前果）
与语义崩坏（「问顾问（问顾问）」「人工智能否解码」「运行时间守护轨迹」等）。
逐条对照英文原文人工定稿，写回 data 与 JSON 覆盖表，再同步代码层覆盖表。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = [
    (
        "Runtime Guardrails for AI Agents: Monitoring and Interrupting Agent Trajectories in Python",
        "AI 智能体的运行时护栏：用 Python 监控与中断智能体轨迹",
        "环境准备：只需较新的 Python 3，无需其他依赖，因为这个「看门狗」仅使用标准库。",
    ),
    (
        "Nano Banana 3 brings precise creative control to your images",
        "Nano Banana 3 为图像创作带来精准控制",
        "Google 推出 Nano Banana 3，支持透明背景与多轮编辑一致性，实现精准图像编辑。了解新功能。",
    ),
    (
        "US charges 3 men with diverting Nvidia GPUs to sell to Megaspeed",
        "美国指控三名男子挪用英伟达 GPU 转售给 Megaspeed",
        "三名男子被指控违反《出口管制改革法案》、共谋走私货物以及共谋欺骗美国。",
    ),
    (
        "The creator of Pokémon Go has built an AI model that mirrors the real world",
        "《宝可梦 GO》缔造者打造出映射真实世界的 AI 模型",
        "Niantic Spatial 发布 Vega——一个能将照片与传感器数据快速转化为真实世界精确 3D 地图的 AI 模型。"
        "该公司是从 Niantic（爆款手游《宝可梦 GO》的开发商）分拆出来的，称该模型将帮助机器在现实世界中导航。"
        "当今前沿模型在理解物理世界方面越来越好，但由于它们基于文字和图像训练，对现实的呈现通常并不及时。"
        "AI 实验室还在构建基于视频训练的生成式「世界模型」，试图像大语言模型预测下一个词那样，通过预测下一帧来理解物理世界。"
        "这种方法可以生成有效的真实空间表征，但容易受幻觉影响，限制了其实用性。",
    ),
    (
        "Google’s Nano Banana 3 AI image generator can match your custom style",
        "Google 的 Nano Banana 3 图像生成器可匹配你的自定义风格",
        "Google 与创作者合作打造了可在 Gemini 和 Nano Banana 3 中使用的自定义风格。"
        "Google 今日发布新的 Nano Banana 3 图像模型，同时升级 Gemini 应用中的图像生成体验。"
        "此次更新中，你可以建立「自定义风格」用于图像创作，并完成一些过去需在 Photoshop 或 Canva 等更强编辑器中才能做的简单调整。"
        "Nano Banana 3 的一大变化是支持编辑单个对象：你可以用十六进制色值更改对象颜色，或将文字设为特定字体。"
        "你还可以让背景透明，并让图像适配不同的宽高比。",
    ),
    (
        "Google Wants AI Art to Grow Up—and Hired an Ex-Apple Designer to Lead the Effort",
        "Google 希望 AI 艺术走向成熟——聘请一位前苹果设计师来领衔",
        "前 iPhone 摄像头设计师 Johnnie Manzari 如今效力于 DeepMind，他告诉 WIRED，AI 图像工具需要超越文本提示。"
        "今天，Google 推出了一款新的界面，用于制作更高质量的图像。",
    ),
    (
        "Create and edit images in Search with Nano Banana 3, our best image model yet.",
        "用我们迄今最强的图像模型 Nano Banana 3，在搜索中创建和编辑图像",
        "在 Google 搜索中使用 Nano Banana 3 创建和编辑图像，支持精确的分步编辑与透明背景。了解新功能。",
    ),
    (
        "See what worked in 2026 before you plan 2027, with Ask Advisor in Google Analytics.",
        "用 Google Analytics 中的 Ask Advisor 复盘 2026 成效，再规划 2027",
        "在 Google Analytics 中使用 Ask Advisor 回顾 2026 年的成果，借助对话式 Gemini 洞察诊断表现。了解详情。",
    ),
    (
        "Google’s Nano Banana 3 adds layers to take on pro image editing",
        "Google 的 Nano Banana 3 加入图层功能，对标专业图像编辑",
        "该公司表示，新模型比前代更擅长区分对象，可将图片拆分为图层，并支持多轮编辑。",
    ),
    (
        "SOCi Launches Local Marketing Workflows for AI Agents and Teams",
        "SOCi 推出面向 AI 智能体与团队的本地营销工作流",
        "SOCi 于 2026 年 12 月 8 日推出 LVI Studio 和客户之声（Voice of Customer），"
        "将门店级可见度评分与客户反馈分析打通，供 AI 智能体和营销团队使用。"
        "这些产品解决了多门店品牌的实际痛点：仪表盘可以识别哪些门店表现不佳，但仍需有人在各门店完成后续工作。"
        "这既是规模问题，也是衡量问题。",
    ),
    (
        "Unsealed Indictment Adds Shuwei Shao to Nvidia Server Diversion Case",
        "解封起诉书将邵书伟列入英伟达服务器转运案",
        "据美联社报道，2026 年 12 月 8 日解封的一份更新版联邦起诉书，新增中国一家电子公司首席执行官兼所有者"
        "邵书伟（Shuwei “Sam” Shao）为被告。检方指控以 Megaspeed 名义将搭载英伟达芯片的超微（Super Micro）服务器转运至中国。"
        "新指控称他负责为服务器采购提供资金并协调运往中国；据信他目前在中国，未被美国羁押。",
    ),
    (
        "Prateek Dixit, Co-Founder of Pocket FM – Interview Series",
        "Pocket FM 联合创始人 Prateek Dixit 访谈",
        "Prateek Dixit 是 Pocket FM 的联合创始人，负责连载音频叙事与 AI 驱动内容创作背后的技术。"
        "他在 Flipkart、Grofers 和 Hike 的经历塑造了他的产品规模化思路。"
        "在 Pocket FM，他专注于 AI 如何帮助创作者打造长篇故事、保持叙事一致性，并触达跨语言受众。"
        "Pocket FM 是一个围绕跨类型、跨语言连载小说构建的音频娱乐平台。",
    ),
    (
        "Disaggregated Prefill and Decode",
        "预填充与解码分离（Disaggregated Prefill and Decode）",
        "本文概述分为五部分：• 请求与 KV 状态流转 • 两阶段队列模拟 • KV 传输的盈亏平衡点 • 部署、故障与测量 • 实验性 vLLM 示例。"
        "在共置（colocated）引擎中，单个 worker 同时处理两个阶段，并将缓存保存在同一设备上。",
    ),
    (
        "Google unveils Nano Banana 3 image model supporting transparency and layers",
        "Google 发布 Nano Banana 3 图像模型，支持透明背景与图层",
        "Google 的「AI 荒季」已然结束。在接连发布一批文本和音频模型后，该公司继 2026 年初推出 Nano Banana 2 之后，如今重返图像领域。"
        "Nano Banana 3 今日上线，Google 称其吸收了过去一年在图像生成方面收到的大量反馈。"
        "得益于 Gemini 的真实世界知识，新模型有望提升准确度，同时改进多轮编辑并支持透明背景与图层。"
        "新模型直接命名为 Nano Banana 3——Google 放弃了更具体的 Gemini 血统命名方式（例如 Nano Banana 2.1 曾叫 Gemini 3.1 Flash Image）。"
        "公司甚至不确认该模型是否属于 Gemini 4 家族，只说它「基于 Gemini 的核心智能」。多轮编辑一致性是 Nano Banana 3 的一大重点。",
    ),
    (
        "Google Launches Nano Banana 3 With Layered Image Editing",
        "Google 推出 Nano Banana 3，支持分层图像编辑",
        "Google 于 2026 年 12 月 8 日推出 Nano Banana 3，并重新设计了 Gemini 应用中的图像生成与编辑体验。"
        "此次发布聚焦于更精细的修改控制：用户可以隔离对象、将平面图像拆分为图层，并单独更改元素，而无需重新生成整个场景。"
        "Nano Banana 3 正在面向消费者、开发者和企业产品全球推出。",
    ),
    (
        "Slava Orekoff, Co-Founder and CEO of Numica – Interview Series",
        "Numica 联合创始人兼 CEO Slava Orekoff 访谈",
        "Slava Orekoff 是 Numica 的联合创始人兼 CEO，正在为美国小企业打造一家技术驱动的会计事务所。"
        "他拥有超过 25 年的商业、会计与技术经验，其中包括在 SAP 十余年的工作经历，并晋升至高级副总裁。"
        "他 17 岁时就编写了第一款会计软件，如今专注于将会计专业知识、AI 与本地事务所建立的关系相结合。",
    ),
    (
        "Can AI Decode the Parts of Human Biology Science Has Overlooked?",
        "AI 能解码科学尚未弄清的人类生物学领域吗？",
        "上周，诺华（Novartis）CEO Vas Narasimhan 对 AI 行业领袖的预测提出质疑——后者称该技术可在五到十年内帮助治愈癌症等疾病。"
        "他认为，科学家对人类生物学仍了解得太少，无法可靠预测身体会如何对新疗法作出反应。",
    ),
    (
        "Pinecone Brings One-Click Pg_pinecone Deployment to Render",
        "Pinecone 让 pg_pinecone 在 Render 上一键部署",
        "Pinecone 于 2026 年 12 月 8 日宣布在 Render 模板库中提供 pg_pinecone 模板，"
        "可一键部署预装并启用向量搜索扩展的 PostgreSQL 18。"
        "需要注意的基础设施限制是：随着数据表增长，pgvector 的 HNSW 图索引需要更多内存，"
        "而每个 Render 套餐的内存是固定的，因此不断增长的索引可能迫使数据库升级到更大的套餐。",
    ),
    (
        "Niantic Spatial Introduces Vega for 3D Reconstruction and Localization",
        "Niantic Spatial 推出 Vega，用于 3D 重建与定位",
        "Niantic Spatial 于 2026 年 12 月 8 日推出基础模型 Vega，旨在将图像与传感器数据转化为具有真实尺度的 3D 重建结果和视觉定位地图。"
        "这种结合方式让机构可以扫描现场用于检查或机器人仿真，再用同一空间参照来定位现场的相机或机器。",
    ),
    (
        "AI-fueled chip shortage will add $300 to new car prices by 2027, report says",
        "报告称，AI 引发的芯片短缺将使 2027 年新车价格上涨 300 美元",
        "由于 AI 数据中心引发的全球半导体短缺，想买新车的人可能要支付更高的价格。"
        "这是大型科技公司争夺全球有限芯片产能的最新连锁反应。"
        "据汽车情报机构 Mobility Global 在《华尔街日报》报道中的分析，由于车企难以与科技公司在芯片供应上竞争，"
        "2027 年新车平均价格将上涨 300 美元。尽管芯片短缺尚未普遍导致汽车生产延误，"
        "但《华尔街日报》指出，日本斯巴鲁（Subaru）被迫在 10 月和 11 月暂时停用其美国工厂数日。",
    ),
]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    # 备份覆盖表，便于回滚
    for path in (T_JSON, S_JSON):
        shutil.copyfile(path, path + ".bak.0200patrol1209")

    titles = load(T_JSON)
    summaries = load(S_JSON)
    for en, zh_title, zh_summary in FIXES:
        titles[en] = zh_title
        summaries[en] = zh_summary
    save(T_JSON, titles)
    save(S_JSON, summaries)
    print("[fix_0200] 覆盖表已写入 %d 条定稿" % len(FIXES))

    data = load(DATA_FILE)
    hit = 0
    for it in data.get("items", []):
        en = it.get("title", "")
        for fix_en, zh_title, zh_summary in FIXES:
            if en == fix_en:
                it["title_zh"] = zh_title
                it["summary_zh"] = zh_summary
                it["translated"] = True
                hit += 1
                break
    save(DATA_FILE, data)
    print("[fix_0200] data/news.json 回填 %d 条" % hit)
    if hit != len(FIXES):
        raise SystemExit("标题匹配数 %d 与定稿数 %d 不一致，请检查" % (hit, len(FIXES)))


if __name__ == "__main__":
    main()
