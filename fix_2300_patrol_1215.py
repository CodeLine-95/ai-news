# -*- coding: utf-8 -*-
"""23:00 例行巡检定点人工定稿：本轮补抓 27 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过 22:00 整点调度，进程 23:00 被平台拉起后首轮补抓（21:00~23:00
时段，总数 3057->3086，滚动清理 1 条最旧）。引擎就绪后已用 NLLB 回填译文，
但专名误译与机翻腔严重（Claude 三模型 Haiku/Sonnet/Opus 被音译为"海库/
索尼特/欧普斯"、Creatio→"创意"、Irregular→"不定期"、Sibill→"西比尔"、
Wipfli→"威普利"、Notre Dame→"圣母院"、Manycore→"多重"、Halter→"哈尔特"、
BVIO/Violoop→"宝维奥/紫"、Grip→"抓捕"、Salt Labs→"盐实验室"、Cyolo→"赛洛"、
Aurascape→"欧拉斯卡普"、FaceSign→"脸签"、Kaldune→"卡尔杜恩"、Freebuff 两条
重复公司名需保留原文等），遂按英文原文人工定稿，写入 news.json、两覆盖表，
再经 regen_overrides.py 同步代码层。

27 条均为科技/商业资讯，无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Claude Enterprise gets an automatic model router that picks between Haiku, Sonnet, and Opus": {
        "title_zh": "Claude Enterprise 上线自动模型路由器，可在 Haiku、Sonnet 与 Opus 之间选择",
        "summary_zh": "Claude Enterprise 客户现在可以让自动路由器为每次对话选择合适的模型来处理。",
    },
    "Oversight Makes Spend-Audit AI Agents Generally Available": {
        "title_zh": "Oversight 让支出审计 AI 智能体正式可用",
        "summary_zh": "Oversight 于 2026 年 12 月 15 日宣布其 Actions AI 智能体正式商用（GA），新老客户均可将该产品作为附加授权能力引入。据正式可用公告，在受支持的工作流内，该软件可将被标记的支出异常依次完成证据收集与授权跟进，然后予以解决或上报，而由财务团队始终掌握重要决策的控制权。",
    },
    "Creatio Introduces AI Accelerator for Enterprise Software Delivery": {
        "title_zh": "Creatio 推出面向企业软件交付的 AI 加速器",
        "summary_zh": "Creatio 客户可借助新的 AI Accelerator 把业务文档转化为可运行的应用程序，由专门的 AI 智能体承担交付工作，而由人来把控关键决策。该产品于 2026 年 12 月 15 日作为公司 Winter 2027 版本的一部分推出，为独立产品，通过 Creatio 销售团队销售，覆盖企业软件全生命周期。",
    },
    "Salt Labs Bypasses Conversational Guardrails at 20 Major Brands": {
        "title_zh": "Salt Labs 绕过 20 个大品牌的对话安全护栏",
        "summary_zh": "Salt Labs 在 2026 年 12 月 15 日发布的研究中表示，在为期七天的挑战中，其测试的 20 个公开可访问的大品牌聊天机器人全部可被诱导偏离预设角色。没有一个机器人泄露个人或敏感信息，也未允许任何潜在恶意操作，但研究人员获取了系统提示词与内部智能体指令，并将这些机器人用于通用模型交互。",
    },
    "Wipfli Brings Construction AI Agent to U.S. Sage Intacct Users": {
        "title_zh": "Wipfli 将建筑行业 AI 智能体带给美国 Sage Intacct 用户",
        "summary_zh": "使用 Sage Intacct 的建筑公司现在可通过 Wipfli 的 Job Insights Agent，用自然语言查询实际成本、挣值与项目财务健康状况。Wipfli 于 2026 年 12 月 15 日宣布，该 AI 智能体已在美国 Sage Agent Marketplace 上架，通过 Sage Copilot 在 Sage Intacct 内运行，面向需要将财务结果与运营表现关联起来的建筑及其他项目型企业。",
    },
    "What Businesses Should Do About the December Cryptography Warnings": {
        "title_zh": "企业应如何应对 12 月的密码学警告",
        "summary_zh": "12 月的密码学警告既不必引发恐慌，也不应让人掉以轻心，但它确实给企业领导者一个加快加密升级规划的理由。从何入手？从需要长期保密的信息，以及改造耗时最长的系统开始。这能让团队有时间核实每项升级究竟保护了什么，并在正式上线前演练如何回滚。",
    },
    "Sibill Raises €25.6M Series B to Expand AI Accounting Platform": {
        "title_zh": "Sibill 完成 2560 万欧元 B 轮融资，扩展 AI 会计平台",
        "summary_zh": "Sibill 已完成 2560 万欧元 B 轮融资，用于扩展其面向中小企业（SME）与会计师事务所的 AI 会计与财务管理平台，把新资金投入更深度的自动化与产品开发。联合领投方 CDP Venture Capital SGR 于 2026 年 12 月 15 日宣布该轮融资，通过其 Large Ventures 基金与总部位于马德里的 Kfund 共同投资，现有投资方 Creandum 与 Keen Venture Partners 亦参与其中。",
    },
    "Irregular Raises $200M at $1.5B Valuation to Expand AI Model Testing": {
        "title_zh": "Irregular 以 15 亿美元估值融资 2 亿美元，扩展 AI 模型测试业务",
        "summary_zh": "Irregular 已融资 2 亿美元，估值达 15 亿美元，用于扩展其 AI 模型测试业务。Greenoaks 领投了 2026 年 12 月 15 日宣布的这轮融资，Thrive Capital、红杉资本（Sequoia）与 Redpoint Ventures 亦参与其中。这家总部位于特拉维夫的公司计划把目前约 60 人的团队扩大，并改进其测试环境及其他 AI 训练基础设施。Irregular 预计 2027 年需求将增长，正为此轮扩张做准备。",
    },
    "Freebuff raises $15M as it bets ads can pay for free AI tools": {
        "title_zh": "Freebuff 融资 1500 万美元，押注广告可为免费 AI 工具买单",
        "summary_zh": "这家获 Y Combinator 支持的初创公司称，其拥有 100 万用户，年经常性收入达 750 万美元。",
    },
    "Canva Brings 22 Image, Video and Audio Models Into Dream Lab": {
        "title_zh": "Canva 将 22 个图像、视频与音频模型引入 Dream Lab",
        "summary_zh": "Canva 正重新推出 Dream Lab，把 22 个图像、视频与音频模型整合进同一个工作区。创作者可让 Kling、Seedance 与 MiniMax 处理同一个镜头、对比结果，并直接在 Canva 的视频编辑器中打开想要的成片。此前 Canva 往往是团队为别处制作的素材做收尾的地方，而 Dream Lab 让他们也有理由从这里开始创作。当第一条成片就是关键时，这种转变尤为重要。",
    },
    "Cyolo Finds One in Five Exploited Flaws Had Been Public for at Least a Year": {
        "title_zh": "Cyolo 发现五分之一的在野利用漏洞已公开至少一年",
        "summary_zh": "Cyolo 发现，被列入 CISA 已知利用漏洞清单的漏洞中，有五分之一在列入清单前至少已公开披露一年。对只能在计划停机期间打补丁的工厂而言，这意味着即便新漏洞不断出现，也应把老漏洞继续留在优先处理清单上。",
    },
    "Cloud Storage Flaw Puts Patch Ownership in Focus for AI Teams": {
        "title_zh": "云存储漏洞让 AI 团队重新审视补丁责任归属",
        "summary_zh": "Act Security 称其在 30 多种对象存储实现中发现一处漏洞。本文梳理了 AI 团队应向其供应商或维护者核实哪些事项。",
    },
    "Aurascape Raises $55 Million to Unify Security for AI Apps and Agents": {
        "title_zh": "Aurascape 融资 5500 万美元，统一 AI 应用与智能体的安全能力",
        "summary_zh": "Aurascape 的 B 轮融资支持一个将设备、网络与云端管控统一到同一策略之下的平台，面向 AI 应用与智能体提供安全防护。",
    },
    "FaceSign Raises $3.7 Million to Add Human Checks to High-Risk Transactions": {
        "title_zh": "FaceSign 融资 370 万美元，为高风险交易引入人工核验",
        "summary_zh": "FaceSign 表示，其 370 万美元种子轮融资将用于在高风险数字交易中引入人工审批核验机制。",
    },
    "Telecom AI in 2027: Networks Will Repair More Faults Before Customers Notice": {
        "title_zh": "2027 年电信 AI：网络将在客户察觉之前修复更多故障",
        "summary_zh": "最好的网络修复，或许是客户从未察觉的那一次。要做到这一点，仅检测异常还不够：运营商必须理解成因、选择处置动作，并避免在别处引发新问题。这一链条往往横跨多代供应商的设备与软件。到 2027 年，电信 AI 将越来越多地以这整个闭环来衡量。",
    },
    "3 things we learned from 60 million AI interactions": {
        "title_zh": "从 6000 万次 AI 交互中我们学到的 3 件事",
        "summary_zh": "AI 如今已触及近五分之四的职业，但九成对话发生在工作场景之外。以下是我们最新的 ATLAS 数据揭示的其他发现。",
    },
    "After almost folding, Freebuff gets a second lease of life with $13.3M in funding": {
        "title_zh": "几近倒闭后，Freebuff 获 1330 万美元资金重获新生",
        "summary_zh": "如今仍在自己写代码的开发者已寥寥无几。随着 Claude Code 与 Cursor 等 AI 编程工具的出现，大多数开发者干脆用「氛围编程」（vibe coding）来完成应用。",
    },
    "Grip Robotics raises $3M for AI-powered robots that pull plastic out of organic waste": {
        "title_zh": "Grip Robotics 融资 300 万美元，开发从有机废物中分拣塑料的 AI 机器人",
        "summary_zh": "废物分拣机器人初创公司 Grip Robotics Sàrl 今日宣布完成 300 万美元新融资。该公司制造的 AI 驱动机器人，可从有机废物中把塑料污染物分拣出来。",
    },
    "Notre Dame Trains AI to Flag Abuse Against Athletes Earlier": {
        "title_zh": "圣母大学训练 AI，更早识别针对运动员的言语攻击",
        "summary_zh": "圣母大学于 2026 年 12 月 15 日表示，该校研究人员正在训练 AI 模型，以更早识别针对运动员的攻击性言论，包括隐藏在隐语中的敌意。该平台仍在开发中；在运动员看到有害帖子前对其进行过滤的服务，目前仍属较长期的设想，而非已可用工具。圣母大学 Lucy 家族捐赠讲席教授 Nitesh Chawla 参与了该项目。",
    },
    "AI startup Kaldune launches Laura to deliver finished professional services work": {
        "title_zh": "AI 初创公司 Kaldune 推出 Laura，交付完工的专业服务成果",
        "summary_zh": "AI 初创公司 Kaldune 今日推出 Laura——一位 AI 创意总监，与一支专家智能体团队协作，为任何规模的企业交付完工的专业服务成果。客户只需用通俗语言描述需求，Laura 的团队便会从头到尾完成工作。",
    },
    "Ice Miller Selects Harvey for Firmwide Legal AI Rollout": {
        "title_zh": "Ice Miller 选定 Harvey，在全所推广法律 AI",
        "summary_zh": "Ice Miller 在覆盖四个业务领域的试点与评估后，选定 Harvey 供全所使用，将这一法律 AI 平台纳入该律所已批准使用的 AI 工具组合。2026 年 12 月 15 日的决定标志着该系统从评估阶段走出，律所希望在保留律师复核与验证的前提下，加快处理复杂信息的工作。评估涵盖公司业务、诉讼等领域。",
    },
    "Manycore Tech Turns Real-World Spaces Into Robot Training Environments": {
        "title_zh": "群核科技把真实世界空间变成机器人训练环境",
        "summary_zh": "群核科技（Manycore Tech）推出基础设施，可把在物理空间采集的数据转化为用于机器人训练的交互式仿真。该公司于 2026 年 12 月 15 日在杭州举办的年度空间智能峰会上发布了基于 SpatialVerse 的系统。其重建与资产生成工作流旨在减少人工 3D 建模，同时提供任务设计、机器人策略训练等工具。",
    },
    "Google Study Finds AI Use Spans Most Jobs but Remains Shallow": {
        "title_zh": "谷歌研究：AI 使用覆盖大多数工作，但程度仍较浅",
        "summary_zh": "根据谷歌 2026 年 12 月 15 日发布的 ATLAS 2.0 分析（基于 6000 万条去标识化交互），对话式 AI 已渗透到占全球就业 90% 以上的职业，但工作场景中的使用仍集中在一小组共性活动上。其结果是「广泛覆盖而非整体改变」：AI 出现在大多数工作中，却很少占据工作的大部分内容。",
    },
    "US$5.3B Post-Money Valuation Follows Halter’s US$255M Series F Raise": {
        "title_zh": "Halter 完成 2.55 亿美元 F 轮融资，投后估值达 53 亿美元",
        "summary_zh": "Halter 已完成 2.55 亿美元 F 轮融资，投后估值 53 亿美元。这家总部位于奥克兰的公司于 2026 年 12 月 15 日宣布，这笔资金将加速产品开发并支持国际扩张。Blackbird 领投，ICONIQ 与 DST Global 作为新投资方加入，Skip Capital、BOND、Founders Fund 与 Icehouse Ventures 亦参与其中。",
    },
    "BVIO Raises $22M Seed to Scale Violoop Production and Delivery": {
        "title_zh": "BVIO 融资 2200 万美元种子轮，扩大 Violoop 的生产与交付",
        "summary_zh": "BVIO Technology 已完成 2200 万美元种子融资，用于扩大 Violoop 的生产与交付。Violoop 是该公司推出的一款巴掌大小的设备，可在现有电脑上跑 AI 任务。BVIO 表示，2026 年 12 月 15 日的这轮融资还将加速其 Personal Agentic Computing 平台的开发——这是一套横跨 AI 模型、软件与专用硬件的架构，让人与智能体能够并肩协作。",
    },
    "Freebuff Raises $13.3M Series A to Accelerate Hiring and Marketing": {
        "title_zh": "Freebuff 完成 1330 万美元 A 轮融资，加速招聘与营销",
        "summary_zh": "Freebuff 已完成由 Standard Capital 领投的 1330 万美元 A 轮融资，计划用这笔资金加快其广告资助型消费 AI 应用的招聘与营销。这家总部位于旧金山的公司于 2026 年 12 月 15 日宣布，该轮融资使其累计融资额达到 1500 万美元，Y Combinator、Vercel 与 Pioneer 也是其投资方。",
    },
    "AI startup Aesona raises $6.2M to try to prevent a world where disagreement doesn’t exist": {
        "title_zh": "AI 初创公司 Aesona 融资 620 万美元，试图避免一个「不再有分歧」的世界",
        "summary_zh": "如果问 AI 初创公司 Aesona 的联合创始人兼首席执行官 Ian Huang，当今人工智能最大的问题是什么，他会直言不讳：它正在摧毁人类思想的多样性，而这并非一个好方向。为扭转这一趋势，Aesona 刚刚完成一轮融资。",
    },
    "Vicarius Adds AI Protection for Vulnerabilities That Can’t Be Patched Yet": {
        "title_zh": "Vicarius 为暂无法修补的漏洞增添 AI 防护",
        "summary_zh": "某厂商在周二公布一处安全漏洞，而负责该应用的团队要到周末才能让它下线。Vicarius 正是瞄准这一时间差，推出 vShieldAI——对其漏洞管理平台的补充，让团队在等待永久修复方案期间，也能保护部分受影响系统。Vicarius 于 12 月 15 日宣布该功能，并称将于 2027 年 1 月 1 日可用。",
    },
    "How scientists really use AI, according to new data": {
        "title_zh": "新数据揭示：科学家究竟如何使用 AI",
        "summary_zh": "谷歌、Google DeepMind 与 MIT FutureTech 的最新研究表明，科学家如何使用 AI 来节省时间并回答新问题。",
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
