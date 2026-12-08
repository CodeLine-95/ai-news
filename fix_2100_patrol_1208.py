# -*- coding: utf-8 -*-
"""2026-12-08 21:00 例行巡检：人工定稿 18:00 以来新增 17 条机翻硬伤译文。

覆盖 18:00/19:00/20:00/21:00 四轮自动抓取入库的 17 条新资讯。NLLB-200 机翻
主要问题：品牌名误译（Anthropic→「人类国家」、Emerald AI's→「Emerald AIs」、
Inco→「印科」、Zapata→「扎帕塔」）、术语误译（AI orchestrated→「AI 配套」、
release gates→「释放门户」）、语序与病句等。逐条定稿后写覆盖表并回写 news.json。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "AI is turning the search for anti-aging pills into a faster, cheaper race, though proof remains elusive": {
        "title": "AI 让抗衰老药物的筛选变成更快、更便宜的竞赛，但证据仍难以获得",
        "summary": "哈佛大学遗传学家戴维·辛克莱（David Sinclair）称，长寿研究正迎来自己的「ChatGPT 时刻」。借助 AI，他的实验室仅用几周就筛选了 650 亿个虚拟分子寻找抗衰老化合物，而过去这需要 160 年。不过辛克莱在同行中颇具争议，且与该行业存在深厚的利益关联。",
    },
    "Microsoft Asks Congress to Pass Comprehensive AI Safety Legislation": {
        "title": "微软敦促美国国会通过全面的 AI 安全立法",
        "summary": "微软副董事长兼总裁布拉德·史密斯（Brad Smith）于 2026 年 12 月 8 日呼吁国会在 2027 年上半年通过全面、两党支持的 AI 安全立法，包括在前沿模型发布前实施强制性的政府评估。根据该框架，若官员认定模型风险过高，可叫停或推迟发布并要求进一步的安全工作。史密斯在白皮书中公布了该框架，并在华盛顿特区召集各方领导人会商。",
    },
    "Corilus Deploys Multilingual Voice Agents for Primary Care Calls": {
        "title": "Corilus 为基层医疗来电部署多语种语音智能体",
        "summary": "Corilus 与 PolyAI 于 2026 年 12 月 8 日宣布，已在覆盖比利时和法国 7 万多名医疗专业人员的网络中部署 PolyAI 语音智能体，用于预约挂号和转接紧急患者诉求。这套多语种系统取代了老旧的交互式语音应答（IVR）技术，旨在缓解欧洲基层医疗前台接待能力严重不足的危机。智能体可用佛兰芒语、多种荷兰语方言、法语和英语接听电话。",
    },
    "NTT DOCOMO Ventures Invests in Emerald AI’s Grid-Flexible Software": {
        "title": "NTT DOCOMO Ventures 投资 Emerald AI 的电网弹性调度软件",
        "summary": "NTT DOCOMO Ventures 于 2026 年 12 月 8 日宣布，其管理的基金已投资总部位于华盛顿特区的初创公司 Emerald AI。该公司的软件可根据电力供需变化调整 AI 数据中心的用电量。Emerald AI 与 NTT DOCOMO BUSINESS 还签署谅解备忘录，探索将该技术用于日本的 AI 工作负载，目前处于评估及潜在业务开发阶段，尚未形成成熟的商业部署。",
    },
    "Zapata Survey: Quantum Adoption Is Rising, but Only 17% Have Reached the Pilot Stage or Beyond": {
        "title": "Zapata 调查：量子技术应用升温，但仅 17% 的企业进入试点或更成熟阶段",
        "summary": "Zapata 委托开展的一项调查发现，自称采用量子技术的企业比例有所上升，但多数「采用者」仍处于探索使用场景的阶段。",
    },
    "AI systems raise more money and collect more signatures than seasoned pros": {
        "title": "研究：AI 系统募款与征集签名的能力已超过资深专业人士",
        "summary": "英国 AI 安全研究所回顾了为期两年、涉及 8 万多名参与者的 AI 影响力研究。语言模型在募款和说服力上超过了世界冠军辩手与专业筹款人；10 分钟的 AI 对话让签署请愿书的比例翻了一倍。在某些情况下，模型的优势来自更快的速度。",
    },
    "A Chinese policy voice wants Europe to see American AI dominance, not Chinese overcapacity, as the real threat": {
        "title": "中国政策研究者：欧洲真正的威胁是美国 AI 主导，而非中国产能过剩",
        "summary": "中国分析师高志凯（Victor Gao）认为，开源 AI 是抵御美国技术主导的关键武器。将 AI 控制权交给外国公司的国家，可能同时失去主权与文化身份。他还批评德国的能源政策，并警告美国 AI 泡沫可能面临破裂。",
    },
    "AI swimming safety startup Lynxight makes a splash with $15M in funding": {
        "title": "AI 游泳安全初创公司 Lynxight 融资 1500 万美元，引发关注",
        "summary": "以色列游泳安全初创公司 Lynxight Ltd. 宣布完成 1500 万美元融资，计划将其 AI 安全平台推广至美国数千座游泳池。",
    },
    "OpenAI Builds AI-Powered Performance Factory to Keep ChatGPT Running Fast": {
        "title": "OpenAI 打造 AI 驱动的性能工厂，让 ChatGPT 保持快速响应",
        "summary": "OpenAI 开发了一套自主性能工程系统，利用 Codex 智能体排查并协助解决 ChatGPT 中的性能回退问题。",
    },
    "State Officials Ask Index Providers to Delay Anthropic’s Inclusion": {
        "title": "美国多州官员要求指数提供商推迟将 Anthropic 纳入指数",
        "summary": "路透社 2026 年 12 月 8 日报道，来自美国五个州的财政部长和审计长致信纳斯达克与富时罗素，要求推迟 Anthropic 原定的指数纳入安排，并警告过快纳入可能让投资者面对交易历史较短、波动较大的股票。",
    },
    "Eclipse Foundation Launches Beta AI Registry for Agent Approvals": {
        "title": "Eclipse 基金会推出 AI 智能体审批注册表测试版",
        "summary": "Eclipse 基金会于 2026 年 12 月 8 日宣布 AI Registry 进入测试阶段。这个共享目录首批收录 1500 多个 AI 智能体组件，并标明发布者与审批者。其核心特点是「联邦式信任」：各组织自行作出审批决定，组件被收录并不意味着它被普遍认定为安全。",
    },
    "New York Times sues Elon Musk’s SpaceX over Grok copyright infringement": {
        "title": "《纽约时报》起诉埃隆·马斯克的 SpaceX，指控 Grok 侵犯版权",
        "summary": "《纽约时报》起诉埃隆·马斯克旗下的 SpaceX，指控该公司非法使用其新闻文章训练和运行 AI 聊天机器人 Grok。诉讼于周一在旧金山联邦法院提起，称 SpaceX 将 Grok 宣传为新闻来源，且该聊天机器人会照搬或「近乎转述」时报内容。诉状列举了 Grok 逐字输出时报文章片段的例子，称这分流了时报的网站流量并减少订阅需求。（图注：埃隆·马斯克 2026 年 9 月 29 日摄于华盛顿特区，摄影：AFP/Getty Images。）",
    },
    "Caris Life Sciences Plans 10-Year AI Study of 1 Million Adults": {
        "title": "Caris Life Sciences 启动为期 10 年、覆盖 100 万成年人的 AI 研究",
        "summary": "Caris Life Sciences 于 2026 年 12 月 8 日公布 AFFECTai 研究：这是一项前瞻性观察研究，计划招募 100 万名 45 岁及以上的美国成年人并随访 10 年。研究旨在把重复分子检测数据与临床事件关联起来供 AI 分析，长期目标是基于患者特异性靶点开发个性化疫苗。",
    },
    "Inco AI wants to speed up AI inference using, you guessed it, AI agents": {
        "title": "Inco AI 想用 AI 智能体加速 AI 推理——没错，就是 AI 智能体",
        "summary": "成立仅六个月、刚融资 4500 万美元的初创公司 Inco，正用 AI 智能体让其他 AI 运行得更快、更便宜。但由于所需芯片价格昂贵、研究成果又对外免费开放，公司押注自己来之不易的工程经验能保持领先。",
    },
    "Digital Twins vs. Digital Employees: Who Really Has Access to Your Systems?": {
        "title": "数字孪生与数字员工：谁真正能访问你的系统？",
        "summary": "AI 无疑正在改变网络活动的规模与节奏。Anthropic 在近期报告中描述了其称为首例有公开报道的、由 AI orchestrated 的网络间谍行动。该公司称，一名威胁行为者利用其 AI 编程工具试图渗透约 30 个目标，其中少数得手。报告指出，从侦察到凭据窃取，大部分工作由系统完成，人类参与有限。",
    },
    "TITAN Group Taps Infosys for Companywide AI and Digital Capability Hub": {
        "title": "TITAN 集团选择 Infosys 建设全公司 AI 与数字化能力中心",
        "summary": "Infosys 与 TITAN 集团于 2026 年 12 月 8 日宣布长期合作，将 AI 与自动化融入 TITAN 的全球运营并打造全球数字化能力中心。合作把 AI 从单个工厂场景扩展到覆盖制造、供应链、面向客户业务和企业职能的技术底座。",
    },
    "Article Series: Engineering on Shifting Ground: Building Dependable AI Systems": {
        "title": "系列文章：在流沙之上做工程——构建可靠的 AI 系统",
        "summary": "本系列汇集 QCon AI 工程的多个重点项目，探讨在输出不稳定、模型持续变化的情况下如何构建可靠的 AI 系统。三篇文章分别涉及药品不良事件抽取、可疑活动报告起草和 I-9 表格审查，涵盖可靠性检查、证据溯源、发布闸门、人工复核以及防篡改决策记录。",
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
        print("[fix_2100_1208] 已更新覆盖表:", os.path.basename(path), "改动", changed, "条")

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
        print("[fix_2100_1208] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_2100_1208] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
