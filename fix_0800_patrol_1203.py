# -*- coding: utf-8 -*-
"""08:00 例行巡检：人工定稿本轮新增及上轮遗留条目的机翻硬伤。

NLLB 对专有名词与领域词存在系统性硬伤，本轮典型问题：
  - OpenAI's Emissions→「目标 OpenAI 的排放」（targets 误作名词）
  - Character.ai 收购方「Smirks and Pangs」被拆成「Smirks 和」残缺标题
  - Forward-deployed engineering→「前进部署工程」（应为前置部署工程）
  - data management, context and Anthropic→「数据管理，文本和人类技术」
  - ChatGPTforce 语境下 Salesforce in ChatGPT 插件被误译
  - Tape Out→「提供了」（应为流片）；Optical Engines→「光学发动机」（应为光引擎）
人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0800patrol1203"
TZ = timezone(timedelta(hours=8))

# 键为英文标题的唯一前缀（规避弯引号等字符差异），值为 (中文标题, 中文摘要)
FIX_BY_PREFIX = {
    "New Human Rights Complaint Targets OpenAI": (
        "新的人权投诉直指 OpenAI 的碳排放",
        "一份提交给联合国的投诉估计，到 2030 年，OpenAI 的碳排放量可能相当于一个中等规模国家的水平。",
    ),
    "Character.ai Selects Smirks and Pangs": (
        "Character.ai 选定 Smirks and Pangs 作为平台买家",
        "Character.ai 于 2026 年 12 月 2 日宣布，在法院监督的破产拍卖中，Smirks and Pangs Acquisition LLC 赢得其消费者平台，"
        "Disney Worldwide Services, Inc. 则赢得另外的资产。两笔出价分别为逾 3200 万美元现金及其他有价值对价、2000 万美元。"
        "中标通知记录了 2026 年 12 月 1 日的现场拍卖，并逐项列明平台出价为 2470 万美元加非现金对价。",
    ),
    "Databases and on-prem models": (
        "数据库与本地部署模型：AWS 以数据管理、上下文和 Anthropic 构建 AI 战略",
        "在前一天发布一系列支持 AI 智能体作为企业客户的公告之后，Amazon Web Services Inc. 今天进一步详解了"
        "它将如何应对围绕这一路径的诸多棘手技术问题。",
    ),
    "Forward-deployed engineering helps AWS": (
        "前置部署工程助力 AWS 将物理 AI 推向生产",
        "前置部署工程已成为连接前景可期的物理 AI 原型与能在真实世界中安全运行的机器之间的桥梁。"
        "弥合这一差距正是 Amazon Web Services Inc. 的关注重点。",
    ),
    "Salesforce Puts CRM Actions and Proactive Agents": (
        "Salesforce 将 CRM 操作与主动式智能体接入 ChatGPT",
        "Salesforce 与 OpenAI 于 2026 年 12 月 2 日宣布推出 ChatGPTforce，这是一项扩展的合作伙伴关系，"
        "把实时客户记录与业务工作流程接入 ChatGPT 的语音界面和主动式 AI 智能体。"
        "增强版 Salesforce in ChatGPT 插件现已上线，Salesforce 称 ChatGPT 每周用户已超过 12 亿。"
        "这项合作不止于 Salesforce in ChatGPT 插件。",
    ),
    "AI brings new intelligence to legacy industrial": (
        "AI 为传统工业自动化系统注入新智能",
        "工业自动化依赖可编程逻辑控制器（PLC），即控制制造设备与流程的工业计算机。"
        "PLCs.ai Inc. 正把人工智能应用到这些系统中，让底层代码更容易被制造人员理解和使用。"
        "该公司成立于 2024 年，利用知识图谱建立工业设备、软件与制造流程之间的关系。",
    ),
    "Zeta Global Agrees to Acquire Tealium": (
        "Zeta Global 同意收购 Tealium，补强 AI 数据基础设施",
        "Zeta Global 于 2026 年 12 月 2 日宣布，已达成最终协议，以 5.25 亿美元的前期现金加股票收购 Tealium，"
        "旨在把这家客户数据公司的实时采集、身份识别与同意管理能力纳入其 AthenaOS AI 平台。"
        "前期对价包括 1.75 亿美元现金和交割时交付的 3.50 亿美元 Zeta A 类普通股，可按惯例调整。",
    ),
    "Ayar Labs and MediaTek Tape Out": (
        "Ayar Labs 与 MediaTek 流片光引擎，面向 AI 横向扩展",
        "Ayar Labs 于 2026 年 12 月 2 日宣布，它与 MediaTek 已在台积电 COUPE 平台上完成一组联合开发光引擎的流片，"
        "使面向定制 AI 芯片的一套光接口迈向首片硅并进入客户评估阶段。"
        "该产品组合涵盖多代光计算互连多源协议（OCI-MSA）规范。",
    ),
    "Anthropic Finds Agentic Code Review": (
        "Anthropic 研究发现：逻辑缺陷测试中智能体代码审查胜过模糊测试",
        "Anthropic 于 2026 年 12 月 2 日发布研究显示，一个简单的智能体代码审查配置在没有提示的情况下，"
        "重新发现了 21 个历史软件逻辑缺陷中的 11 个，而 LLM 辅助的模糊测试和符号执行一个也没找到。"
        "该研究还记录了 Caliptra、macOS、Rust 编译器和 eBPF 中此前未知的问题。",
    ),
    "Bernie Sanders declares AI a": (
        "伯尼·桑德斯称 AI 是「全国紧急状态」，呼吁国会「防止人类遭遇灾难」",
        "这位参议员的警告发出之际，AI 正是国会山的焦点话题——NVIDIA 首席执行官黄仁勋正在向多位议员作证。",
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
    matched_prefixes = set()
    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for it in data.get("items", []):
        title = it.get("title") or ""
        for prefix, (zh_t, zh_s) in FIX_BY_PREFIX.items():
            if title.startswith(prefix):
                it["title_zh"] = zh_t
                it["summary_zh"] = zh_s
                it["translated"] = True
                it["method"] = "manual"
                t[title] = zh_t
                s[title] = zh_s
                hits += 1
                matched_prefixes.add(prefix)
                break

    now = datetime.now(TZ).replace(second=0, microsecond=0)
    nxt = now.replace(minute=0) + timedelta(hours=1)
    data["last_update"] = now.isoformat()
    data["next_update"] = nxt.isoformat()

    save(DATA, data)
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    missing = set(FIX_BY_PREFIX) - matched_prefixes
    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX_BY_PREFIX)))
    if missing:
        print("[fix] 未命中前缀:", missing)
    print("[fix] last_update=%s next_update=%s" % (data["last_update"], data["next_update"]))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX_BY_PREFIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
