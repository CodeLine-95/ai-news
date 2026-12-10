# -*- coding: utf-8 -*-
"""2026-12-10 23:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

本轮 22:00~23:00 抓取新增 9 条英文资讯（均 method=nllb），逐条核对英文
原文后定稿。典型硬伤：shadow AI→「掩盖 AI」（应为影子 AI）、
ZoomInfo/Lavender/Tech Mahindra/CoreWeave 等公司名音译错误、
Kinase–Substrate→「基因子」、frontier AI→「边境人工智能」（应为前沿）、
Anthropic data center→「人类数据中心」（Anthropic 为公司名）等。

定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Exclusive: Arcjet extends runtime security to shadow AI, agent identity and content moderation": {
        "title": "独家：Arcjet 将运行时安全扩展至影子 AI、智能体身份与内容审核",
        "summary": "运行时安全公司 Arcjet Labs Inc. 今日宣布一系列新产品，旨在为企业使用的、自建的或接触到的每一个 AI 智能体提供一套统一规则。",
    },
    "From Experimentation to Adoption: The Trust Gap in AI": {
        "title": "从实验到落地：AI 的信任鸿沟",
        "summary": "企业正快速扩大 AI 的使用。然而随着采用加速，许多组织发现，部署 AI 比建立支撑其规模化所需的信任更容易。麦肯锡《AI 信任成熟度调查》显示，仅有 30% 的组织在 AI 战略、治理与智能体 AI 方面达到较成熟的阶段。随着新工具不断涌现、试点项目激增，领导团队正面临拿出可衡量成果的压力。",
    },
    "ZoomInfo Acquires Lavender to Add Reply Intelligence to AI Agents": {
        "title": "ZoomInfo 收购 Lavender，为 AI 智能体加入回复智能",
        "summary": "ZoomInfo 已收购 Lavender，为销售、营销人员及 AI 智能体开发者提供模型，用于预测每位收件人会如何回复销售邮件。ZoomInfo 于 2026 年 12 月 10 日宣布，该技术将整合进 GTM One 与 GTM.ai，让用户自身的回复结果反过来指导后续外联。Lavender 的专有模型基于超过 20 亿封邮件训练，可估计某位读者是否会打开、阅读或回复消息。",
    },
    "Tech Mahindra Brings Agentic AI to Medical Device Safety Monitoring": {
        "title": "Tech Mahindra 将智能体 AI 引入医疗器械安全监测",
        "summary": "医疗健康与生命科学机构现可委托 Tech Mahindra 部署一套用于上市后监管（PMS）的智能体 AI 平台，整合医疗器械投诉处理、安全信号检测与法规监测。Tech Mahindra 于 2026 年 12 月 10 日宣布这套由 3Analytics 驱动的系统正式可用；其在 AWS Marketplace 上的上架采用专业服务交付模式，通过私有报价而非自助订阅来定制定价。",
    },
    "CoreWeave Plans 192.5 MW AI Data Center Campus in Indiantown, Florida": {
        "title": "CoreWeave 计划在佛罗里达州印第安敦建设 192.5 兆瓦 AI 数据中心园区",
        "summary": "CoreWeave 提议在佛罗里达州印第安敦原佛罗里达钢铁厂旧址建设一座 192.5 兆瓦的 AI 数据中心园区，以扩展其 AI 云平台背后的基础设施。CoreWeave 于 2026 年 12 月 10 日发布公告，列明招聘、公用事业与环境方面的承诺，但该园区仍需获得审批、完成公用事业审查并敲定最终协议，尚无确定的建设或运营时间表。",
    },
    "AlphaFold Kinome Predicts Kinase–Substrate Links in Six Species": {
        "title": "AlphaFold Kinome 预测六种物种中的激酶—底物关联",
        "summary": "生物学家现在可以查询 Google DeepMind 的 AlphaFold Kinome 预测结果，该图谱对最可能在蛋白质丝氨酸与苏氨酸位点上添加磷酸标签的酶进行排序，数据来自覆盖六种物种、包含 1.547 亿组激酶—位点配对的新图谱。该资源于 2026 年 12 月 10 日与 EMBL 欧洲生物信息学研究所（EMBL-EBI）联合发布，旨在缩小实验室对协调细胞决策的分子开关的搜索范围。",
    },
    "US Officials Warn Frontier AI Labs Over Office Security Gaps": {
        "title": "美国官员警告前沿 AI 实验室存在办公场所安全漏洞",
        "summary": "据 Axios 于 2026 年 12 月 10 日报道，美国国家安全官员警告称，前沿 AI 公司正在普通、安防松懈的湾区办公室中开发强大的未发布模型，他们担心这些场所容易遭到黑客攻击与间谍活动。相关担忧涉及员工访问权限、远程办公与办公室布局，与此同时，美国国家安全局（NSA）正在对这些模型开展安全风险审查。",
    },
    "XPENG Adds Hong Kong Centre to Global Physical AI Research Network": {
        "title": "小鹏汽车在中国香港设立中心，纳入全球具身 AI 研究网络",
        "summary": "小鹏汽车于 2026 年 12 月 10 日宣布，已在中国香港科学园设立研发中心，为其国际研究网络新增一处专注机器人与通用智能的站点。小鹏已将其具身 AI 实验室迁至该地，并计划把该中心发展成其在中国内地以外最大的研发设施。",
    },
    "Nscale’s Anthropic data center on hold as Nvidia’s austerity bites": {
        "title": "英伟达收紧开支波及 Nscale，为 Anthropic 建设的数据中心停工",
        "summary": "英伟达的紧缩时代似乎影响到了 Nscale——该公司表示，已暂停为其客户 Anthropic 建设的数据中心施工。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
