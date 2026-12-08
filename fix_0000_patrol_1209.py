# -*- coding: utf-8 -*-
"""2026-12-09 00:00 例行巡检：人工定稿本轮 22:00 整点抓取新增的 11 条资讯。

NLLB 对专有名词（Tide / Epana / Obin / Quanta / SpaceXAI 等）与常见术语的
机翻存在明显误译，逐条人工核对英文原文后定稿标题与摘要。
回写 news.json + JSON 覆盖表，再生成代码层 manual_overrides.py，
确保本地与线上（持久卷 data/）一致。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Nvidia keeps finding out about chip diversion from journalists": {
        "title": "英伟达屡屡从记者那里得知芯片被转运的消息",
        "summary": "许多高管似乎是从《纽约时报》2025 年 10 月的一篇报道中才得知 Megaspeed 存在的问题。",
    },
    "Tide Introduces Multi-User AI Agent for Finance and Admin Tasks": {
        "title": "Tide 推出面向财务与行政任务的多用户 AI 智能体",
        "summary": "Tide 于 2026 年 12 月 8 日宣布推出 Tide Assist，在其面向小企业财务与行政管理的应用中加入一款专用 AI 智能体。该功能先向部分会员开放；主动监测与常驻规则计划在未来阶段推出，尚未公布时间。Tide Assist 通过内置权限支持多用户，让业主和员工能与同一个智能体协作。首席执行官 Oliver Prill 将其形容为「虚拟同事」。",
    },
    "Epana Raises $118M to Develop AI-Guided Autoimmune Medicines": {
        "title": "Epana 融资 1.18 亿美元，开发 AI 指导的自身免疫药物",
        "summary": "Epana 于 2026 年 12 月 8 日宣布获得 1.18 亿美元融资。这家位于旧金山的公司正式亮相，致力于开发针对自身免疫性疾病和慢性炎症性疾病的精准药物。其 AI 平台旨在找出导致疾病的细胞，并指导针对这些细胞的疗法；持久缓解是其研发药物的目标，而非已经报告的临床结果。",
    },
    "Roblox brings its AI game creation tool Build to the US": {
        "title": "Roblox 将其 AI 游戏创作工具 Build 带到美国",
        "summary": "Roblox 称，已有超过 130 万名玩家使用 Build 创作了超过 30 万款游戏。",
    },
    "Obin Raises $28M Series A to Scale Governed AI Agents in Finance": {
        "title": "Obin 完成 2800 万美元 A 轮融资，扩大金融领域受治理 AI 智能体的规模",
        "summary": "Obin 于 2026 年 12 月 8 日宣布完成由 Peak XV Partners 领投的 2800 万美元 A 轮融资，纽约人寿作为战略投资者参投，现有投资者 Motive Partners 继续参与。这家企业 AI 公司累计融资额达 3500 万美元，正推动 AI 智能体从试点走向金融机构的实际生产环境。",
    },
    "Sovereign AI Reference Design Validated on Intel TDX and OpenShift": {
        "title": "主权 AI 参考设计在 Intel TDX 与 OpenShift 上完成验证",
        "summary": "Duality Technologies 于 2026 年 12 月 8 日宣布与 Intel、红帽合作，并验证了面向主权 AI 的联合参考架构。该设计面向在私有、主权及公共基础设施上运行敏感工作负载的政府与受监管企业，对数据和模型的控制基于经核验的执行条件，而不仅仅是基础设施所在的位置。",
    },
    "Berries Expands Mental Health AI Beyond Notes Into Clinical Workflows": {
        "title": "Berries 将心理健康 AI 从记录笔记扩展到临床工作流",
        "summary": "Berries 于 2026 年 12 月 8 日宣布，其面向美国和加拿大心理健康专业人员的 AI 助理正从记录笔记扩展到支持会诊前、会诊中和会诊后的工作，包括会诊准备、结构化记录、治疗方案的生成与更新、信函、临床洞察，以及诊断和计费代码建议。临床医生仍需负责审核并确认临床决策与记录。",
    },
    "Quantum Machines Launches Quanta for Autonomous Qubit Calibration": {
        "title": "Quantum Machines 推出 Quanta，实现量子比特自主校准",
        "summary": "Quantum Machines（QM）于 2026 年 12 月 8 日发布 Quanta。这一智能体 AI 系统可在无人干预的情况下校准一台全新、未经表征的量子处理器上的门操作，即使此前从未接触过该设备也能完成。Quanta 内置于 QM 的控制栈，首个版本聚焦校准，每一步都对技术团队可见且可编辑。",
    },
    "The New York Times sues SpaceXAI for allegedly training Grok on its copyrighted work": {
        "title": "《纽约时报》起诉 SpaceXAI，指控其用受版权保护的作品训练 Grok",
        "summary": "《纽约时报》此前已对 OpenAI、微软和 Perplexity 提起类似诉讼。",
    },
    "EDB Makes Agent Governance Generally Available in Postgres AI": {
        "title": "EDB 在 Postgres AI 中正式推出智能体治理功能",
        "summary": "EnterpriseDB 于 2026 年 12 月 8 日宣布，Agent Governance 已在 EDB Postgres AI（PG AI）中正式可用。该功能把智能体的身份和声明任务与其可使用的权限和工具绑定，在 Postgres 内部执行管控，而不只依赖模型指令。EDB 还公布了一项委托研究的结果：在其测试配置下，806 项治理决策全部判断正确。该测试将 EDB 原生智能体运行时与数据库控制一并评估，而其他平台则通过基准提供的极简智能体访问。因此这一分数比较的是特定配置下的治理结果，并非对智能体运行时的同类对比测试。",
    },
    "Amazon Releases Ergo, a 1.1T-Parameter Open-Weight Agentic Model": {
        "title": "亚马逊发布 Ergo：1.1 万亿参数的开放权重智能体模型",
        "summary": "亚马逊近日推出开放权重的智能体推理模型 Ergo。Ergo 是一个拥有 1.1 万亿参数的混合专家（MoE）模型，在七项编码基准上优于其他美国开放权重模型，并在其中四项上击败所有开放权重模型。",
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
        print("[fix_0000_1209] 更新覆盖表:", os.path.basename(path), "改动", changed)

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
        it["method"] = "manual_patrol_0000_1209"
        hit += 1
        print("[fix_0000_1209] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_0000_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
