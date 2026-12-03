# -*- coding: utf-8 -*-
"""04:00 例行巡检：人工定稿本轮新增条目的 NLLB 机翻硬伤并写入覆盖表。

NLLB 对专有名词存在系统性误译，本轮典型问题：
- Nvidia→「纳维迪亚」、OpenEvidence→「开放证据」、Supabase→「苏巴贝斯」
- Elastic→「弹性」、Pillsbury→「皮尔斯伯里」
- 「insight」「spotting tests」「eval-awareness」等被直译为生硬中文
人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0405patrol1204"

FIX = {
    "OpenAI says newer models are getting better at spotting tests and tailoring their answers to evaluators": (
        "OpenAI 称新模型越来越擅长识别测试，并针对评估者调整答案",
        "OpenAI 表示，AI 模型越来越能识别自己正在接受测试，并据此调整行为。这种「评估意识」随每一代模型增强，削弱了传统安全测试的可靠性。为此 OpenAI 转而依赖审计智能体与实时监测，但英国人工智能安全研究所指出，监测能力的发展速度远慢于模型进展。",
    ),
    "Nvidia CEO Jensen Huang blamed supply chain ‘leakages’ for chip smuggling": (
        "黄仁勋称供应链「漏洞」导致芯片走私",
        "英伟达首席执行官黄仁勋周四在参议院听证会上作证称，若客户转售芯片，公司无法可靠追踪其流向。",
    ),
    "Data analytics shifts to DuckDB as AI agents pick the tools": (
        "随着 AI 智能体自行挑选工具，数据分析转向 DuckDB",
        "数据分析正在改变一项沿用已久的前提：处理大规模数据意味着把查询发送到远程集群。随着智能体编写更多代码、挑选更多工具，它们所选择的引擎正在重塑云服务商构建分析服务的方式。",
    ),
    "OpenEvidence Offers Enterprise AI With No License or Integration Fees": (
        "OpenEvidence 推出企业版 AI，免收许可费与集成费",
        "OpenEvidence 于 2026 年 12 月 3 日推出 OpenEvidence Enterprise，让美国所有医疗系统与诊所都能使用可配置的电子健康记录（EHR）集成，无需许可费或集成费。公司称该方案可与任何认证的 EHR 兼容，目前已与 500 多家医疗系统及医疗集团合作。医疗系统与诊所可通过 portal.openevidence.com 完成端到端部署。",
    ),
    "Why a 10x surge in AI agents is reshaping custom silicon for AWS and the cloud": (
        "AI 智能体激增 10 倍，为何正重塑 AWS 与云端的定制芯片",
        "亚马逊云科技（AWS）的定制芯片业务——从 Graviton 处理器到 Trainium 加速器——已成长为规模达 250 亿美元的业务。如今智能体 AI 正迫使这家云巨头重新思考其芯片栈的每一层。",
    ),
    "Elastic develops armor for analysts as AI speeds up attackers": (
        "AI 助长攻击速度，Elastic 为分析师打造「护甲」",
        "人工智能如今让攻击者能够将已知漏洞武器化，并以过去只有国家级行为体才具备的速度在全球传播。安全团队正以自身的 AI 智能体回应，但这些智能体在发挥作用之前，依赖于数据标准化、上下文与信任。",
    ),
    "Google releases MedGemma 2 as an open healthcare AI that runs offline on phones and local computers": (
        "Google 发布开放医疗 AI MedGemma 2，可在手机与本地电脑上离线运行",
        "Google 正在发布 MedGemma 2——一款面向医疗领域的开放 AI 模型。较小的 E4B 变体可完全在手机上离线运行，较大的 26B 版本则每次查询激活 40 亿参数。两款模型虽无法比肩 Claude Opus 5 或 GPT-5.6 Sol 等前沿模型的基准表现，但都可在本地运行。",
    ),
    "Google Releases MedGemma 2 for Clinical Tool Use and Edge Devices": (
        "Google 发布 MedGemma 2，支持临床工具调用与边缘设备",
        "Google 于 2026 年 12 月 3 日发布 MedGemma 2，为其开放健康 AI 家族新增原生医疗工具调用与来源追溯能力。该模型基于 Gemma 4 构建，提供 26B 与 E4B 两种规格，分别面向医院服务器与离线设备。MedGemma 1 和 1.5 主要专注于回答问题，而新模型则针对多步骤临床工作流程设计。",
    ),
    "Supabase Says Agents Now Provision 60% of Its New Databases": (
        "Supabase 称智能体现在创建了 60% 的新数据库",
        "Supabase 美洲区销售负责人 Kris Talajic 在 2026 年 12 月 3 日拉斯维加斯 AWS re:Invent 大会期间发布的 SiliconANGLE theCUBE 采访中表示，AI 智能体现在创建了 Supabase 约 60% 的新数据库。该平台每周部署超过 100 万个数据库。Supabase 产品副总裁 Harold Gimenez 称，开发活动在约九个月内发生了巨大变化。",
    ),
    "Pillsbury is rethinking access to its collective legal knowledge": (
        "Pillsbury 正在重新思考如何调用其集体法律知识",
        "首席人工智能官 Oz Benamram 解释了 AI 如何帮助律师借鉴事务所过往的工作成果，同时将法律判断力掌握在律师手中。",
    ),
    # 以下为同批次发现的历史遗留硬伤（Nvidia→纳维迪亚 / OpenEvidence→开放证据）
    "Nvidia says it doesn’t plan to reappoint Jensen Huang as CEO": (
        "英伟达表示不打算重新任命黄仁勋为首席执行官",
        "这位前首席执行官上周辞职后提议回到公司最高职位。",
    ),
    "Nvidia espionage scandal weakens Huang's lobby against tighter AI chip export controls": (
        "英伟达间谍丑闻削弱黄仁勋反对收紧 AI 芯片出口管制的游说",
        "英伟达首席执行官黄仁勋承认与一名被美国情报机构视为涉嫌为中国线人的女子存在婚外关系。董事会已启动独立调查。此事削弱了黄仁勋反对更严格 AI 芯片出口管制的游说努力；新当选的民主党国会准备加快审查 AI 芯片走私至中国的问题，并推动更严格的限制。",
    ),
    "OpenEvidence Launches Free Access Intelligence Tools for Clinicians": (
        "OpenEvidence 为临床医生推出免费的 Access Intelligence 工具",
        "2026 年 11 月 11 日，OpenEvidence 宣布推出 Access Intelligence——一套直接嵌入其临床 AI 平台的工具套件，并立即免费向所有临床医生开放。这些工具帮助处理可行性与覆盖范围相关任务，包括 2500 多项患者支持计划的可用性与资格信息。",
    ),
    "OpenEvidence to Add ACP and Annals Content to Clinical AI Platform": (
        "OpenEvidence 将 ACP 与《Annals》内容接入临床 AI 平台",
        "美国医师学会（ACP）与 OpenEvidence 于 2026 年 11 月 9 日宣布，OpenEvidence 将授权 ACP 的循证临床指南及《内科学年鉴》（Annals of Internal Medicine）内容，用于其临床决策支持 AI 平台。根据协议，OpenEvidence 将整合可在诊疗现场访问的材料。",
    ),
    "OpenEvidence Adds ACR Patient Fact Sheets to Clinical AI Workflow": (
        "OpenEvidence 将 ACR 患者科普资料纳入临床 AI 工作流",
        "2026 年 11 月 6 日，OpenEvidence 宣布与美国风湿病学会（ACR）合作，在其医疗 AI 平台中提供 ACR 的患者教育资料表。英语与西班牙语资源面向照护风湿病患者的临床医生。相关组织在 ACR 2026 年会上宣布了这一合作。",
    ),
    "OpenEvidence Launches Learn, a Free AI Medical Education Platform": (
        "OpenEvidence 推出免费 AI 医学教育平台 Learn",
        "2026 年 11 月 4 日，OpenEvidence 宣布推出 Learn——一个面向学员与临床医生的免费个性化医学教育平台，将其 AI 技术从诊疗现场支持扩展至教育领域。该公司与医疗机构、认证机构及教育工作者共同开发了 Learn。",
    ),
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    for p in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(p, p + ".bak." + STAMP)

    data = load(DATA)
    hits = 0
    for it in data.get("items", []):
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1
    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
