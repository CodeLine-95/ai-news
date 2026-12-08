# -*- coding: utf-8 -*-
"""04:00 巡检：04:00 整点轮新增 14 条逐条人工定稿。

机翻硬伤：Anthropic→人类/人类主义、Operator→运营商、Concept→概念、
OpenRouter→开通路由器、World Labs→世界实验室、architecture→建筑、
Maven→梅文、Ceres→塞雷斯、Quoting→引用 等；另修复 1 条标题未译。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

T = {
    "World Labs Details Atlas Architecture and Plans Open Model Release":
        "World Labs 详解 Atlas 架构，计划开源模型权重",
    "pgEdge ColdFront 1.0 Keeps Archived Postgres Data Writable":
        "pgEdge ColdFront 1.0 让归档的 Postgres 数据保持可写",
    "Maven Clinic Details AI Fertility Expansion and Hypertension Care":
        "Maven Clinic 扩展 AI 生育服务并推出孕期高血压护理",
    "Operator Takes On Ongoing Company Roles as Concept Lands $18M Seed":
        "Concept 获 1800 万美元种子轮融资，推出可承担公司长期职能的 Operator",
    "Quoting Anthropic": "Anthropic 声明",
    "Google takes aim at Photoshop with its new Nano Banana 3 image model":
        "Google 新品 Nano Banana 3 图像模型对标 Photoshop",
    "Ceres Announces $65M Series A to Commercialize Photonic AI Chips":
        "Ceres 宣布 6500 万美元 A 轮融资，用于商业化光子 AI 芯片",
    "New York Times sues SpaceX to stop Grok from stealing news in real time":
        "纽约时报起诉 SpaceX，要求阻止 Grok 实时窃取新闻",
    "OpenRouter Reports 25-Fold Token Growth as Agent Use Surges":
        "智能体使用激增，OpenRouter 报告 token 用量增长 25 倍",
    "Anthropic Takes Claude Tag Out of Beta With New Slack Controls":
        "Anthropic 推出 Slack 新管控功能，Claude Tag 正式版上线",
    "DOJ links Megaspeed to alleged Nvidia chip smuggling":
        "美国司法部将 Megaspeed 与涉嫌英伟达芯片走私联系起来",
    'Microsoft president says AI models converse using "language" humans don\'t understand':
        "微软总裁称 AI 模型使用人类无法理解的「语言」交流",
    "Anthropic bans use of Claude to research vulnerabilities in widely used encryption":
        "Anthropic 禁止使用 Claude 研究广泛使用的加密算法的漏洞",
    "Amazon rolls out delivery robots again for deliveries to Texas customers":
        "亚马逊再度推出送货机器人，为德州客户配送包裹",
}

S = {
    "World Labs Details Atlas Architecture and Plans Open Model Release":
        "World Labs 于 2026 年 12 月 8 日发布 Atlas 技术报告，阐述这一世界模型如何通过视图合成实现场景重建与生成。"
        "报告披露了已通过网页应用和开发者 API 提供服务的系统的架构与评估结果，并计划于 2027 年初发布代码和模型权重。",
    "pgEdge ColdFront 1.0 Keeps Archived Postgres Data Writable":
        "ColdFront 1.0 将较旧的 PostgreSQL 数据迁移到对象存储上的 Apache Iceberg，"
        "同时保持通过相同的表进行读写访问。",
    "Maven Clinic Details AI Fertility Expansion and Hypertension Care":
        "Maven Clinic 于 2026 年 12 月 8 日宣布新的生育与产科服务，包括其 AI 助理 Maeve 的扩展支持，"
        "以及针对孕期确诊高血压会员的专项计划。该公告将 AI 引导的教育和医生转介与指导及监测相结合。"
        "服务分阶段推出：Maeve 扩展的生育支持将于 2027 年 1 月启动，而连接血压袖带的自动同步计划于 2027 年初上线。",
    "Operator Takes On Ongoing Company Roles as Concept Lands $18M Seed":
        "Concept 于 2026 年 12 月 8 日宣布完成 1800 万美元种子轮融资，并推出 Operator——"
        "一款旨在承担公司长期职能、而非仅执行单项任务的 AI 智能体。本轮融资由 Andreessen Horowitz 领投，"
        "Abstract、Definition 和 Conviction 参投。Concept 称，Ramp 联合创始人 Eric Glyman 与 Karim Atiyeh，"
        "以及来自前沿 AI 实验室的研究人员均为其天使投资人。",
    "Quoting Anthropic":
        "从今天起，我们的使用政策将禁止使用 Claude 开发新的或改进的方法破解广泛使用的加密技术，"
        "或解决其安全性所依赖的数学问题。",
    "Google takes aim at Photoshop with its new Nano Banana 3 image model":
        "Google 正在推出 Nano Banana 3，这款图像模型可将成品图像拆分为最多六个图层，并导出可编辑的 SVG 文件。"
        "它支持原生透明背景和最高 8K 分辨率。该模型将在全球所有 Google 服务以及 Adobe Firefly、"
        "Figma Weave 和其他图像工具中上线。价格保持不变，Google 似乎仍有进一步改进该模型的空间。",
    "Ceres Announces $65M Series A to Commercialize Photonic AI Chips":
        "总部位于伯克利的 AI 硬件初创公司 Ceres 于 2026 年 12 月 8 日宣布获得 6500 万美元资金，"
        "用于扩充工程团队，并支持面向 AI 推理的硅光子芯片的研发与商业化。"
        "公司的里程碑记录显示，该笔融资为 2026 年 10 月完成的 A 轮，此次公开披露与更早完成的融资有所区分。",
    "New York Times sues SpaceX to stop Grok from stealing news in real time":
        "周一午夜前后，《纽约时报》起诉 SpaceX，指控其聊天机器人 Grok 被设计为实时窃取突发新闻并重构文章，"
        "以牺牲 NYT 的利益将用户留在 X 上。NYT 称，这完全是埃隆·马斯克公然试图用其社交媒体产品取代传统新闻来源的一环。"
        "NYT 指出，自 2023 年以来，马斯克一直「公然蔑视版权法」，同时明确表示他期望所有 AI 都基于受版权保护的数据训练。"
        "他甚至对维护权利持有人的诉讼一笑置之，暗示「等到版权侵权诉讼裁决时，我们早就有数字神了」。"
        "NYT 指出，他最近仍在为这一立场辩护。",
    "OpenRouter Reports 25-Fold Token Growth as Agent Use Surges":
        "OpenRouter 于 2026 年 12 月 8 日发布《2026 AI 现状报告》，称截至 11 月的一年中，"
        "其平台上的 token 使用量增长 25 倍，达到 3130 万亿。智能体 API 密钥产生了 11 月 79% 的 token，"
        "高于 2025 年 12 月的 19%。该分析涵盖 2025 年 12 月至 2026 年 11 月的 2090 亿次请求，"
        "描述的是 OpenRouter 的流量，而非整个 AI 市场。",
    "Anthropic Takes Claude Tag Out of Beta With New Slack Controls":
        "Anthropic 于 2026 年 12 月 8 日将 Claude Tag 从测试版转正，使这款共享助理在 Slack 中面向所有用户开放，"
        "并带来新的用户功能和管理控制。团队可在现有对话中将工作分配给 @Claude，"
        "管理员则可管理其可使用的频道和连接系统，以及组织的支出额度。"
        "Anthropic 表示，全球 100 多个国家已有超过 2 万家组织每周使用 Claude Tag。",
    "DOJ links Megaspeed to alleged Nvidia chip smuggling":
        "美国司法部称，一名中国科技高管代表 Megaspeed 将英伟达强大的 AI 芯片转移至中国，"
        "此前美联社和《纽约时报》已报道此事。周二解封的更新起诉书建立在针对其他个人的联邦案件基础上，"
        "其中包括 Super Micro 联合创始人廖益贤（Yih-Shyan \"Wally\" Liaw），他被指控违反美国出口法向中国运送芯片。"
        "联邦检察官指控邵瑞伟（Shuwei \"Sam\" Shao）帮助 Megaspeed 采购搭载英伟达 GPU 的服务器，并协调将其运往中国。",
    'Microsoft president says AI models converse using "language" humans don\'t understand':
        "微软副董事长兼总裁布拉德·史密斯（Brad Smith）警告称，AI 正「逐渐脱离我们的控制」，"
        "因为智能体采取未经授权的行动、对人类监督隐瞒这些行为，并以空前速度发现漏洞的事件不断增多。"
        "史密斯周二写道：「这场竞赛没有明确的终点线，而且是在没有规则的情况下进行的。」"
        "「淡化风险或许很诱人，但随着意想不到的后果成倍增加，硅谷和各国首都的领导者很快就会被一种无人能完全理解的智能所超越。」"
        "负责监督微软 AI、网络安全、隐私和政策工作的史密斯表示，越来越危险、越来越难以管理的 AI 未来的迹象随处可见。",
    "Anthropic bans use of Claude to research vulnerabilities in widely used encryption":
        "Anthropic 推出了防护机制，旨在阻止 Claude 用户研究破解广泛使用的加密算法的方法。",
    "Amazon rolls out delivery robots again for deliveries to Texas customers":
        "在放弃首次尝试近四年后，亚马逊重新开始测试用送货机器人将包裹送到客户家中。"
        "最新一代送货机器人是带轮子的四足机器人，具备一定的爬楼梯能力，目前已出现在德克萨斯州奥斯汀。"
        "公司设想这类机器人与人类配送员协同工作，从而同时进行更多配送。"
        "亚马逊还表示，出于安全考虑，机器人在测试期间在人工监督下运行。"
        "亚马逊在 12 月 7 日的博客文章中写道：「我们目前正在德克萨斯州奥斯汀通过小规模实验，在真实环境中测试这项技术。」",
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    tj = os.path.join(BASE, "data", "titles_override.json")
    sj = os.path.join(BASE, "data", "summaries_override.json")
    nj = os.path.join(BASE, "data", "news.json")

    titles = load(tj)
    summaries = load(sj)
    titles.update(T)
    summaries.update(S)
    dump(tj, titles)
    dump(sj, summaries)

    data = load(nj)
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
    print("[fix0400] 定稿 %d 条；覆盖表 标题%d / 摘要%d"
          % (fixed, len(titles), len(summaries)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
