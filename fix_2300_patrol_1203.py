# -*- coding: utf-8 -*-
"""23:00 例行巡检：人工定稿 15 条 NLLB 误译条目。

本轮 23:00 整点抓取新增 23 条，调度器已用 NLLB 完成翻译，但部分条目
存在专名音译错误（Intuit→直觉、Mistral→密斯特拉/敏斯特、Majestic Labs→威严实验室、
ControlMonkey→控制基、Domain→域名）、词义错误（Dystopian→迪斯托皮亚、
post-quantum→量子后）以及语义不通（AI Detective→侦探挖掘成本）。
全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：基于英文原文重写标题与摘要。

定稿写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2300patrol1203"

FIX = {
    "Germany’s BSI Urges Faster Post-Quantum Migration as AI Advances": {
        "title_zh": "随着 AI 进展，德国联邦信息安全办公室敦促加快后量子迁移",
        "summary_zh": (
            "德国联邦信息安全办公室（BSI）于 2026 年 12 月 3 日敦促企业、政府机构及其他组织"
            "尽快转向抗量子密码技术，理由是近期 AI 的发展。其现行技术指南还允许在符合 TLS 1.3 "
            "建议的系统中采用三组混合后量子密钥协商机制，为立即迁移提供了选项。"
        ),
    },
    "Intuit Open-Sources NightFalcon for Cross-Service Security Reviews": {
        "title_zh": "Intuit 开源 NightFalcon，用于跨服务安全审查",
        "summary_zh": (
            "Intuit 与 OpenAI 于 2026 年 12 月 3 日发布 NightFalcon，推出一款开源安全审查框架，"
            "可协调 AI 智能体跨服务与代码库追踪漏洞。Intuit 称其已关闭的发现中有 87% 为确认漏洞"
            "并已修复，其余被评估为良性。Intuit 贡献了应用安全与业务流程知识，OpenAI 则在智能体"
            "设计、提示词与 Codex 配置方面提供建议。"
        ),
    },
    "What Domain Experts Must Teach an AI System Before It Can Become a Reliable Product": {
        "title_zh": "领域专家必须教会 AI 系统什么，它才能成为可靠的产品",
        "summary_zh": (
            "人工智能在生成答案、总结文档、编写代码和自动化重复任务方面已经非常出色。然而，"
            "把一项 AI 能力变成可靠的软件产品，远比做出一个令人信服的演示更难。差异往往与模型"
            "本身关系不大，而更多取决于其周围的知识。在大多数企业中，关键决策并不是遵循一套"
            "记录完备的规则来作出的。"
        ),
    },
    "AI Detective Digs Deeper for 25% of Human Cost": {
        "title_zh": "AI 侦探以约 25% 的人力成本挖得更深",
        "summary_zh": (
            "苏黎世联邦理工学院（ETH Zurich）主导的一项新研究发现，AI 智能体能够发现比专业"
            "人类调查者更多的个人隐私信息，而成本仅为后者的约 25%。在 AI 与真实侦探的较量中，"
            "被挖出的秘密包括隐瞒的婚外情、未披露的家庭关系，以及受试者以为网上查不到的家庭住址。"
        ),
    },
    "Mistral AI Introduces Crashtral for Full-Vehicle Crash Simulation": {
        "title_zh": "Mistral AI 推出 Crashtral，用于整车碰撞模拟",
        "summary_zh": (
            "Mistral AI 于 2026 年 12 月 3 日推出 Crashtral——一款物理基础模型，可在数秒内"
            "预测整车正面碰撞轨迹。其最大版本拥有 15 亿参数，作为早期预览提供，计划于 2027 年 "
            "1 月开放权重。Crashtral 正式名称为 Mistral Crash Dynamics，是该公司的首个物理基础"
            "模型，也是其专门的 Forged 系列产品的最新成员。"
        ),
    },
    "Vera Health Tops One Million Clinicians as Vera Search Gains CE Mark": {
        "title_zh": "Vera Health 注册临床医生突破百万，Vera Search 获 CE 认证",
        "summary_zh": (
            "Vera Health 于 2026 年 12 月 3 日宣布，其注册临床医生用户已突破 100 万，且作为平台"
            "核心的搜索引擎 Vera Search 已依据欧盟《医疗器械法规》成为获得 CE 认证的医疗器械。"
            "这一新数字是在 Vera 于 2026 年 10 月 27 日公布融资之后取得的——当时其覆盖范围"
            "为 190 个国家的 80 多万名临床医生。"
        ),
    },
    "AlphaSense Closes $700M Revolving Credit Facility With $200M IPO Accordion": {
        "title_zh": "AlphaSense 落实 7 亿美元循环信贷额度，含 2 亿美元 IPO 弹性条款",
        "summary_zh": (
            "AlphaSense 于 2026 年 12 月 3 日宣布，已完成一笔 7 亿美元的循环信贷额度，"
            "由摩根大通、高盛和摩根士丹利牵头银团。总额中包含 2 亿美元的「IPO 弹性条款」"
            "（IPO accordion），这是公司对一个与首次公开募股相关条款的称呼。"
        ),
    },
    "Mistral introduces Crashtral to bring physics AI simulations to automotive engineering": {
        "title_zh": "Mistral 推出 Crashtral，将物理 AI 模拟引入汽车工程",
        "summary_zh": (
            "法国基础模型开发商 Mistral AI SAS 今日宣布推出其首个物理 AI 模型 Crashtral，"
            "该模型基于 PB 级模拟数据训练，为汽车行业提供碰撞模拟数据。碰撞模拟是一个极其"
            "困难的工程问题，因为一次碰撞涉及众多相互关联的物理现象，且在不到一秒的时间内发生。"
        ),
    },
    "Mistral AI applies language model architecture to vehicle crash physics": {
        "title_zh": "Mistral AI 将语言模型架构应用于车辆碰撞物理",
        "summary_zh": (
            "Mistral AI 正在将 Transformer 架构应用于车辆物理。其新模型「Crashtral」可在数秒内"
            "而非数小时内计算出正面碰撞变形。该模型基于 4 万多次模拟训练，展现出与语言模型类似"
            "的缩放定律。模型权重计划自 2027 年 1 月起在 Hugging Face 上开放发布。"
        ),
    },
    "That Dystopian AI Breakup Service Is Actually a Marketing Stunt": {
        "title_zh": "那个反乌托邦式 AI 分手服务，其实是一场营销噱头",
        "summary_zh": (
            "Gentlr 承诺借助 AI 复制品实现「零断裂」分手。它是一家为宣传恐怖电影而虚构的初创"
            "公司——但它所想象的未来已经到来。"
        ),
    },
    "ControlMonkey Coordinates Cloud Infrastructure and Data Recovery": {
        "title_zh": "ControlMonkey 协调云基础设施与数据恢复",
        "summary_zh": (
            "ControlMonkey 全新的云恢复工作流可恢复基础设施配置，并通过 AWS、Azure 和 Google "
            "Cloud 的原生备份服务协调数据恢复。"
        ),
    },
    "Intuit and OpenAI build NightFalcon to secure complex workflows": {
        "title_zh": "Intuit 与 OpenAI 构建 NightFalcon 以保护复杂工作流",
        "summary_zh": (
            "NightFalcon 将 Intuit 的业务上下文与 OpenAI 的网络安全能力相结合，"
            "以自动化调查并指导修复。"
        ),
    },
    "Majestic Labs Books Orders for Memory-First Prometheus AI Server": {
        "title_zh": "Majestic Labs 斩获内存优先型 Prometheus AI 服务器订单",
        "summary_zh": (
            "Majestic Labs 于 2026 年 12 月 3 日宣布，其内存优先型 AI 服务器 Prometheus 已获得"
            "超过 6 亿美元的客户订单，并预计在智能体 AI 工作负载下，每个活跃智能体的成本将"
            "显著低于 Nvidia 硬件。客户均为正在准备新部署、寻求更经济地运行更大模型的 AI 基础设施"
            "运营商。该公告涉及的是订单，而非新一轮融资。"
        ),
    },
    "Roger Healthcare Raises $30M Series A to Expand Home Health AI": {
        "title_zh": "Roger Healthcare 完成 3000 万美元 A 轮融资，扩展家庭健康 AI",
        "summary_zh": (
            "Roger Healthcare 于 2026 年 12 月 3 日宣布，已完成由 M13 领投的 3000 万美元 A 轮"
            "融资，用于扩展一个为家庭健康机构自动化文档、编码与接诊流程的 AI 平台。SignalFire、"
            "Digital Health Venture Partners、Underdog Labs、Berkeley SkyDeck 和 Alumni Ventures "
            "也参与本轮。M13 投资人 Karl Alomar 与 Morgan Blumberg 随本轮加入 Roger 董事会。"
        ),
    },
    "SANS Survey Finds Low Confidence in Industrial AI Threat Detection": {
        "title_zh": "SANS 调查发现：工业界对 AI 威胁检测信心不足",
        "summary_zh": (
            "由 OPSWAT 赞助的 SANS 调查发现，工业团队正在试点 AI，但对检测和应对 AI 驱动的"
            "攻击的信心仍然有限。"
        ),
    },
}


def backup(path):
    shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
