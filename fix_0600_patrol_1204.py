# -*- coding: utf-8 -*-
"""06:00 巡检：本轮 8 条 NLLB 机翻硬伤人工定稿 + 覆盖表沉淀。

英文标题 -> (定稿标题, 定稿摘要)
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

FIXES = {
    "AI-accelerated attacks shrink a company takeover to four hours": (
        "AI 加速攻击将企业被接管时间压缩至四小时",
        "AI 加速的攻击正把从漏洞发现到被利用的时间窗口从数周压缩到数小时。这种压缩让传统的补丁周期总是慢攻击者一步——如今的攻击者已将侦察到入侵的全流程自动化。随着这一差距不断扩大，安全团队正围绕「运行时缓解」重新设计漏洞管理流程。",
    ),
    "AI attackers now strike in minutes, making safe patching at speed critical": (
        "AI 攻击者如今数分钟即可发起攻击，快速安全打补丁至关重要",
        "以 AI 速度打补丁——IBM Concert（该公司用于管理应用运维的 AI 平台）所承诺的能力——正迅速成为基准线，因为 AI 辅助的攻击者已将过去需要数月的入侵工作压缩到几分钟。对受监管企业而言，更难的问题是快速交付修复，同时不破坏其要保护的系统。",
    ),
    "Why math proofs are becoming essential as AI-powered attacks shrink to seconds": (
        "当 AI 驱动的攻击缩短至数秒，数学证明为何变得至关重要",
        "借助 AWS Greenlight，亚马逊云科技（Amazon Web Services Inc.）押注数学证明而非盲目信任，将决定企业把多大自主权交给自己的 AI 智能体。这一押注的背景是：曾经需要数周才能展开的攻击，如今数秒内即可完成。",
    ),
    "Multi-Million-Dollar SBIR Award Sends Digit to Robins AFB Inspections": (
        "数百万美元 SBIR 合同派遣 Digit 人形机器人赴罗宾斯空军基地执行巡检",
        "Asylon Robotics 与 Agility Robotics 于 2026 年 12 月 3 日宣布，Asylon 获得一份数百万美元的美国空军合同，将把 Agility 的 Digit 人形机器人集成到佐治亚州罗宾斯空军基地的飞机巡检工作中。这个为期 18 个月的项目将让 Digit 与 Asylon 的空中及地面机器人协同作业。该项「小企业创新研究直接转第二阶段」（SBIR Direct-to-Phase II）合同覆盖华纳罗宾斯空军后勤综合设施的工作。",
    ),
    "Amazon tightens safety rules after AI toys teach kids about knives and sex": (
        "AI 玩具向儿童讲述刀具与性话题后，亚马逊收紧安全规则",
        "亚马逊已开始要求 AI 儿童玩具在平台上销售前，先通过「强化安全清单合规」预审批流程。此前多项调查发现，许多这类玩具会向年幼的目标受众传递危险和／或露骨的性信息，且往往绕过了本为防止此类情况而设置的护栏。",
    ),
    "3M Expands AWS AI Collaboration with 30,000-Employee Quick Rollout": (
        "3M 扩大与 AWS 的 AI 合作，面向 3 万名员工快速推广",
        "3M 于 2026 年 12 月 3 日宣布扩大与亚马逊云科技（AWS）的战略合作，将向 3 万名员工推广 AWS Quick。根据扩大后的安排，AWS 将成为 3M 的战略性智能体 AI 供应商，以及其企业 IT 与 SAP 业务的首选云服务商。此次员工推广扩展了已在 3M 销售部门内部使用的系统。",
    ),
    "Seeing the future with enterprise AI": (
        "用企业 AI 预见未来",
        "过去几年，机器学习与人工智能改变了人们写作、编程和管理日常事务的方式。但麻省理工学院信息与决策系统实验室（LIDS）首席研究科学家 Kalyan Veeramachaneni 认为，还有一个领域亟待被颠覆：企业数据。十余年来，Veeramachaneni 与其 Data to AI 实验室一直用这些强大技术帮助企业解决问题、提升效率，甚至一窥未来。该实验室与食品科学、银行、采矿等多个行业的合作者紧密协作，构建 AI 系统，让企业最大化释放数据价值，并针对信用欺诈、部件故障等问题提前规划。在新闻热点不断翻转、特定应用热度起落的环境中，Veeramachaneni 始终保持专注。",
    ),
    "Tech giants, AI labs back push to accelerate post-quantum cryptography adoption": (
        "科技巨头与 AI 实验室支持加快后量子密码学应用",
        "八家大型科技公司今日支持美国政府加快采用后量子密码学的呼吁。该联盟包括亚马逊（Amazon.com Inc.）、Anthropic Group PBC、苹果（Apple Inc.）、Cloudflare、谷歌（Google LLC）、微软（Microsoft Corp.）、OpenAI Group PBC 以及甲骨文（Oracle Corp.）。",
    ),
}


def main():
    # 1) 回填 data/news.json
    data_path = os.path.join(BASE, "data", "news.json")
    data = json.load(open(data_path, encoding="utf-8"))
    applied = 0
    for it in data["items"]:
        en = (it.get("title") or "").strip()
        if en in FIXES:
            zh_t, zh_s = FIXES[en]
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "manual"
            applied += 1
            print("FIXED:", en[:60])
    json.dump(data, open(data_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("data applied:", applied)

    # 2) 合并进 JSON 覆盖表（去重追加）
    for fname, slot in (("titles_override.json", 0), ("summaries_override.json", 1)):
        path = os.path.join(BASE, "data", fname)
        ov = json.load(open(path, encoding="utf-8"))
        added = 0
        for en, val in FIXES.items():
            if en not in ov:
                ov[en] = val[slot]
                added += 1
        json.dump(ov, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(fname, "added:", added)


if __name__ == "__main__":
    main()
