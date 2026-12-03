# -*- coding: utf-8 -*-
"""22:00 例行巡检：人工定稿 10 条 NLLB 误译条目。

- 21:00 抓取 4 条（SiliconANGLE / InfoQ AI）：专名音译（DigitalOcean→数字大海微）、
  数字单位错译（120 million tokens→1 亿 2000 万的内存代币）、术语生硬。
- 22:00 抓取 6 条（Unite.AI）：Anthropic→人类、Elsevier→爱尔塞维尔、
  Agent Identity/Memory 误译为「智能体内存」、重复短语等非中文表达。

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
STAMP = "2200patrol1203"

FIX = {
    "Exclusive: 0G Labs unveils 0GM-2.0 AI model with 120 times the memory of leading AI models": {
        "title_zh": "独家：0G Labs 发布 0GM-2.0 AI 模型，记忆容量达主流模型的 120 倍",
        "summary_zh": (
            "人工智能实验室兼区块链开发商 Zero Gravity Labs Inc.（0G Labs）于 2026 年 12 月 3 日"
            "发布 0GM-2.0：一款拥有 350 亿参数的 AI 模型，可调用多达 1.2 亿 token 的记忆。"
            "这相当于当前主流 AI 模型 100 万 token 上下文窗口的 120 倍。"
        ),
    },
    "Koah Labs and Sail Research try to fix AI’s broken economics with free, ad-supported compute": {
        "title_zh": "Koah Labs 与 Sail Research 试图以广告支持的免费算力修复 AI 商业模式",
        "summary_zh": (
            "人工智能初创公司 Koah Labs Inc. 与 Sail Research Inc. 已结成联盟，试图将广告支持的"
            "上下文广告模式引入 AI 应用，以降低用户使用成本。"
        ),
    },
    "Cyrebro AI raises $25M to become a security platform for managed service providers": {
        "title_zh": "Cyrebro AI 融资 2500 万美元，转型为托管服务商安全平台",
        "summary_zh": (
            "智能体安全运营初创公司 Cyrebro AI 于 2026 年 12 月 3 日宣布获得 2500 万美元战略投资，"
            "用于推动其从托管安全服务商转型为平台，供托管服务商（MSP）与托管安全服务商（MSSP）"
            "构建自有安全业务。"
        ),
    },
    "DigitalOcean MicroVMs Simplify Agentic Workflows with Isolated, Resumable Virtual Machines": {
        "title_zh": "DigitalOcean MicroVMs 以隔离、可恢复的虚拟机简化智能体工作流",
        "summary_zh": (
            "DigitalOcean MicroVMs 现已正式可用，提供快速、隔离、按需的虚拟机，专为 AI 智能体、"
            "编码平台及其他需要安全计算环境的工作负载设计，可暂停与恢复，且无需为空闲算力付费。"
        ),
    },
    "How AI Is Expanding the Possibilities of Spatial Computing": {
        "title_zh": "AI 如何拓展空间计算的可能性",
        "summary_zh": (
            "空间计算是一组让用户能在与三维物理世界的关系中（包括通过传统 2D 屏幕）与内容交互的"
            "技术。随着 AI 能力不断进步，空间计算正变得更具适应性、互动性，并在更广泛的应用场景中"
            "具备实用价值。这些技术结合有望改变人们获取信息、在复杂环境中导航以及与数字体验互动的方式。"
        ),
    },
    "Elsevier Adds ADA Standards and Journals to ClinicalKey AI": {
        "title_zh": "Elsevier 将美国糖尿病协会标准与期刊接入 ClinicalKey AI",
        "summary_zh": (
            "Elsevier 于 2026 年 12 月 3 日宣布，与美国糖尿病协会（ADA）达成的内容协议将糖尿病与"
            "肥胖相关资源接入其临床级 AI 工作空间 ClinicalKey AI；该工作空间可从约 1000 种期刊的"
            "全文文章中提取答案。"
        ),
    },
    "Anthropic Plans Frontier AI Lab in India for Public-Sector Work": {
        "title_zh": "Anthropic 计划在印度设立前沿 AI 实验室，服务公共部门",
        "summary_zh": (
            "路透社 2026 年 12 月 3 日报道，Anthropic 计划于 2027 年初在印度设立应用前沿 AI 实验室，"
            "扩大与政府机构、研究机构及非营利组织的合作。实验室初期将由一小队工程师组成，直接与"
            "中央和邦政府机构、国家机构及非营利组织合作，把 Anthropic 现有 AI 模型应用于公共部门挑战。"
        ),
    },
    "Cato Research Finds Three Patched Data Exposure Flaws in Microsoft 365 Copilot": {
        "title_zh": "Cato 研究发现 Microsoft 365 Copilot 中三个已修复的数据暴露漏洞",
        "summary_zh": (
            "Cato 表示，Microsoft 已修复其报告的 Microsoft 365 Copilot 三个漏洞。该研究指出，"
            "对 AI 助手而言，权限与审计控制仍然至关重要。"
        ),
    },
    "Salesforce Opens AIforce Ecosystem to AI-Native App Builders": {
        "title_zh": "Salesforce 向 AI 原生应用开发者开放 AIforce 生态",
        "summary_zh": (
            "Salesforce 于 2026 年 12 月 3 日宣布扩展其 AIforce 生态，允许 Legora、Lovable、Gamma、"
            "Replit、Vercel 等合作伙伴将 Salesforce 的客户智能、业务流程与受治理的操作带入自己的"
            "AI 应用。此扩展延续了 ChatGPTforce 以及 Salesforce 与 Claude、Microsoft Copilot、"
            "AWS Quick 和 Grok Bot 现有集成的思路。"
        ),
    },
    "Salesforce Introduces Agent Identity and Agent Memory for Enterprises": {
        "title_zh": "Salesforce 为企业推出智能体身份与智能体记忆",
        "summary_zh": (
            "Salesforce 于 2026 年 12 月 3 日推出智能体身份（Agent Identity）与智能体记忆"
            "（Agent Memory）基础设施，为企业 AI 智能体提供独立身份、限定权限与共享业务上下文。"
            "公司称已有超过 100 家早期采用客户使用这些能力，可支持 Salesforce 及第三方 AI 体验中的"
            "智能体。此次发布旨在解决企业智能体部署中基础设施重复建设的问题。"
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
