# -*- coding: utf-8 -*-
"""00:00 巡检：定稿本轮 14 条 NLLB 机翻中的专名与术语硬伤。

本轮新增 14 条，机翻把 SailPoint / Petual / Honeycomb / OpenEvidence /
Tempus AI / MCG Health 等专名直接音译或意译，造成语义错误（如
「帆 Point」「蜜蜂」「时间人工智能」「关怀点」）。本脚本把人工定稿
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
SUFFIX = ".bak.0000patrol1202"

FIXES = [
    {
        "title": "Building the next cognitive network",
        "title_zh": "构建下一代认知网络",
        "summary_zh": (
            "几十年来，经典二进制计算构成了现代数字技术的基础。这种确定性的规则系统高度精确、可预测，"
            "非常适合数学逻辑、电子表格和数据库管理。但如今的工作负载本质上更加模糊且充满概率性："
            "智能体式 AI、先进机器人和分子模拟都天生不可预测、连续且近似。思科孵化引擎 Outshift "
            "高级副总裁兼总经理 Vijoy Pandey 表示：「输入是概率性的，结果也是概率性的，因为这些是优化问题。」"
            "「从来不存在 100% 确定的二进制答案。」"
        ),
    },
    {
        "title": "Book Review: The Human-Machine Company by Lak Ananth with Kevin Maney",
        "title_zh": "书评：《人机公司》——Lak Ananth 与 Kevin Maney 著",
        "summary_zh": (
            "Lak Ananth 与 Kevin Maney 在书中以个人视角阐述如何把人类判断与机器智能结合起来，"
            "以及这种结合对创业者意味着什么。"
        ),
    },
    {
        "title": "SailPoint Adds Real-Time AI Agent Identity Controls to AWS",
        "title_zh": "SailPoint 为 AWS 新增实时 AI 智能体身份控制",
        "summary_zh": (
            "SailPoint 于 2026 年 12 月 1 日宣布与亚马逊云科技（AWS）达成五项集成，新增面向 AI 智能体的"
            "运行时控制、机器身份发现以及泄露凭证检测能力。这些工具在拉斯维加斯举行的 AWS re:Invent 2026 "
            "上亮相，还覆盖统一的人类与机器访问治理，以及跨多账户 AWS 环境的自动化配置。SailPoint 瞄准的是"
            "自主智能体与大语言模型自动化核心业务工作流的部署场景。"
        ),
    },
    {
        "title": "Jensen Huang Says NVIDIA Complied with AI Chip Export Controls",
        "title_zh": "黄仁勋称 NVIDIA 遵守了 AI 芯片出口管制",
        "summary_zh": (
            "CNBC 于 2026 年 12 月 1 日报道，NVIDIA 首席执行官黄仁勋在一份五页书面声明中表示，"
            "他认为公司遵守了出口管制与国家安全法律，且没有向任何他认为正在或将会把受限芯片转运至中国的"
            "客户出售产品。"
        ),
    },
    {
        "title": "Huang defends China chip strategy, denies national security violations",
        "title_zh": "黄仁勋为对华芯片策略辩护，否认违反国家安全规定",
        "summary_zh": (
            "NVIDIA 首席执行官黄仁勋在国会证词中为向中国出售 AI 芯片辩护，否认违反出口管制，"
            "并就在国家安全审查背景下其与一名疑似中国情报人员的关系作出说明。"
        ),
    },
    {
        "title": "Petual Raises $25M Series A to Expand AI Audit Automation",
        "title_zh": "Petual 完成 2500 万美元 A 轮融资，扩展 AI 审计自动化",
        "summary_zh": (
            "Petual 于 2026 年 12 月 1 日宣布完成由 ICONIQ 领投的 2500 万美元 A 轮融资，"
            "将把其 AI 软件从自动化控制测试扩展到内部审计生命周期的更多环节。现有投资方 Andreessen Horowitz、"
            "First Round Capital 与 Cowboy Ventures 参投。此轮融资距 2026 年 4 月的 2000 万美元种子轮不远，"
            "Petual 披露的累计融资额达 4500 万美元。"
        ),
    },
    {
        "title": "Read Jensen Huang’s opening remarks to Congress: ‘I made serious mistakes’",
        "title_zh": "阅读黄仁勋致国会的开场陈述：「我犯了严重错误」",
        "summary_zh": (
            "NVIDIA 首席执行官黄仁勋表示，在与 Alice Huang 的「往来」中，他「并不认为」对方是间谍或中国代理人。"
            "黄仁勋周二在国会山作证时提交了这份开场陈述，议员们将就他与这位前 Megaspeed 高管的关系所带来的"
            "国家安全疑虑展开质询。声明称，他「从未收到」美国政府针对 Alice Huang 的「防御性情报简报」。"
        ),
    },
    {
        "title": "Kodiak AI Details Safety Case for Planned Driverless Highway Launch",
        "title_zh": "Kodiak AI 详述计划中的无人值守高速公路运营安全论证",
        "summary_zh": (
            "Kodiak AI 于 2026 年 12 月 1 日发布《2026 年自愿安全自评报告》，详细说明其在 2026 年底前推出"
            "无安全员驾驶舱的商业高速公路服务的安全论证。Kodiak 称，截至 2026 年 10 月底，其长途运营准备度"
            "指标达到 99%；安全论证未完成前不会上线。"
        ),
    },
    {
        "title": "Honeycomb Launches AI SRE Agents for Proactive Reliability Work",
        "title_zh": "Honeycomb 推出 AI SRE 智能体，主动处理可靠性工作",
        "summary_zh": (
            "Honeycomb 于 2026 年 12 月 1 日宣布，其目标智能体（Goal Agents）与个人智能体（Personal Agents）"
            "正式全面可用，将 AI 站点可靠性工程（SRE）产品从按需调查协助扩展到围绕团队设定运营目标的后台工作。"
            "个人智能体通过 Honeycomb Intelligence 向所有用户开放；目标智能体面向 Pro 与企业版套餐，"
            "客户超额后可加购目标智能体时长包。"
        ),
    },
    {
        "title": "OpenEvidence to Bring ACS Surgical Guidance to Point-of-Care AI",
        "title_zh": "OpenEvidence 将美国外科医师学会手术指南接入临床 AI",
        "summary_zh": (
            "美国外科医师学会（ACS）与 OpenEvidence 于 2026 年 12 月 1 日宣布合作，"
            "将通过 OpenEvidence 的临床 AI 平台提供 ACS 手术指南、质量标准与教育资源，供临床诊疗和床旁决策使用。"
            "当临床医生提出的问题相关时，平台会调取 ACS 内容与同行评审文献。"
        ),
    },
    {
        "title": "Konstantin Katsev, Venture Partner at VEYRA Capital – Interview Series",
        "title_zh": "VEYRA Capital 风险合伙人 Konstantin Katsev 访谈",
        "summary_zh": (
            "Konstantin Katsev 是 VEYRA Capital 的风险合伙人，拥有科技、消费、教育和房地产领域的创业与投资经验。"
            "他评估 AI 公司时关注三点：能否解决高成本的业务问题、能否在真实工作流中可靠执行、"
            "能否带来可衡量的财务价值。他还会考察运营环境、客户关系与问责机制——这些决定了一家 AI 企业能否持续经营。"
        ),
    },
    {
        "title": "MCG Health Launches AI Tool to Draft Medical-Necessity Appeals",
        "title_zh": "MCG Health 推出 AI 工具，自动起草医疗必要性申诉信",
        "summary_zh": (
            "MCG Health 于 2026 年 12 月 1 日推出 MCG Indicia Appeals——一款辅助性 AI 软件，"
            "可为医院起草针对「医疗必要性」拒赔的申诉信。MCG 表示，该软件能在五分钟内把电子健康记录（EHR）"
            "中的临床与行政信息转化为草稿，最终批准权仍由人工审核者掌握。软件直接从 EHR 提取患者就诊细节，"
            "并让每份草稿与 MCG 护理指南中的最新证据保持一致。"
        ),
    },
    {
        "title": "Tempus AI Closes Personalis Deal to Expand AI Cancer Monitoring",
        "title_zh": "Tempus AI 完成收购 Personalis，扩展 AI 癌症监测能力",
        "summary_zh": (
            "Tempus AI 于 2026 年 12 月 1 日宣布完成对 Personalis 的收购，"
            "将这家癌症检测公司的「肿瘤知情微小残留病灶」技术纳入其 AI 驱动的精准肿瘤学平台。Tempus 支付约"
            "6 亿美元现金，并发行约 9 亿美元的 A 类普通股。Personalis 的 NeXT Personal 检测旨在发现循环肿瘤"
            "DNA 的微量痕迹。"
        ),
    },
    {
        "title": "Devesh Mittal, Co-Founder and Head of Engineering at Exaforce – Interview Series",
        "title_zh": "Exaforce 联合创始人兼工程负责人 Devesh Mittal 访谈",
        "summary_zh": (
            "Devesh Mittal 是 Exaforce 的联合创始人兼工程负责人。他的职业经历涵盖 ASIC 设计、网络、"
            "云基础设施与应用安全，曾在爱立信、NVIDIA、Volterra 和 F5 任职。这些经验塑造了他的关注点："
            "围绕经过验证的数据、身份上下文，以及模型推理与生产动作之间的清晰边界，构建可靠的 AI 安全系统。"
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
