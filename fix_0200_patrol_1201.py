# -*- coding: utf-8 -*-
"""2026-12-01 02:00 例行巡检：定稿 6 条遗留 NLLB 机翻硬伤。

问题包括：品牌误译（Rival Security→竞争对手的安全、Rad AI→人工智能项目、
NeuBird→纽鸟、Sectra→部门）、术语错译（Stealth Exit→隐形出口、
Radiology→放射性、Decoupling Retrieval from Reasoning→从推理中获取解脱、
Mount Sinai→山西）以及摘要品牌错译。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
"""
import json
import os
import re

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "NeuBird Puts Its AI SRE in Charge of Governed Incident Response": (
        "NeuBird 让其 AI SRE 智能体主导受管控的事件响应",
        "NeuBird 于 2026 年 11 月 30 日发布 Incident Command（事件指挥）功能，让其 AI 站点可靠性工程（SRE）"
        "智能体在调查、协调、修复与记录全流程担任事件指挥官角色。人工审批关卡决定工程师在哪个环节介入响应。"
        "此前，NeuBird 通过 Slack、Jira、终端以及网页和桌面应用交付分析结果，需要响应人员在事件通话中口头转述这些分析。",
    ),
    "Rival Security Announces $10M Seed Round and Stealth Exit": (
        "网络安全初创公司 Rival Security 完成 1000 万美元种子轮融资，正式结束隐身状态",
        "Rival Security 于 2026 年 11 月 30 日宣布正式结束隐身状态，并由 CRV 领投完成 1000 万美元种子轮融资。"
        "Maple Capital、Guillermo Rauch 与 Squared Circle Ventures 亦参与投资。"
        "这家初创公司正在开发面向网络安全的智能体运行框架，使 AI 智能体能够适配各组织的环境、工具与流程。"
        "由于融资到位极早，公司甚至还没来得及确定名称；它的第一位付费客户也是首位使用其软件的人。",
    ),
    "Rad AI Projects 20% US Radiology Reporting Reach, Adds AI Partners": (
        "Rad AI 预计其报告软件覆盖全美 20% 的放射学市场，并新增 AI 合作伙伴",
        "Rad AI 于 2026 年 11 月 30 日宣布，其报告软件预计将覆盖美国放射学市场的 20%，每年逾 8000 万次检查。"
        "同时，公司公布了新的影像 AI 合作伙伴关系以及更广泛的影像系统集成，"
        "旨在把外部分析结果与测量数据直接写入放射科医生的报告中。",
    ),
    "DoorDash Cuts LLM Search Costs by 98% by Decoupling Retrieval from Reasoning": (
        "DoorDash 通过解耦检索与推理，将 LLM 搜索成本降低 98%",
        "DoorDash 推出 Decoupled Search Grounding——一个兼容 MCP 的网关，将网页检索与 LLM 推理分离。"
        "它支持可互换的搜索服务商、精确与语义缓存、可配置的检索深度以及服务商故障回退。"
        "在生产环境的查询意图评估中，该方案在保持与原生搜索接地相当准确率的同时，将搜索成本降低逾 98%。",
    ),
    "3 ways AI is changing the healthcare revenue cycle": (
        "AI 改变医疗收入周期的三种方式",
        "医疗收入周期依赖团队调查被拒赔的申诉、核对付款方规则，并判断哪些问题需要人工介入。"
        "AI 智能体可以承担其中部分工作，但更难的问题是如何把它们融入医疗系统的运作方式。"
        "以 Mount Sinai Health System（西奈山医疗系统）为例，其实践展示了落地路径。",
    ),
    "Mount Sinai Chooses Sectra’s AI-Assisted Radiology Reporting": (
        "西奈山医疗系统选用 Sectra 的 AI 辅助放射学报告方案",
        "Sectra 于 2026 年 11 月 4 日宣布达成一项为期七年的协议，将由其 AI 辅助的 Sectra Reporting 模块"
        "通过 Sectra One Cloud 部署到西奈山医疗系统的全部放射学服务中，每年覆盖逾 120 万次检查。"
        "该纽约医疗系统计划于 2027 年春季上线。Sectra 称，西奈山是美国首家在放射学报告方面与其合作的医疗系统。",
    ),
}


def put_override(path, key, value):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    d[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def upsert_py_dict(src, dict_name, mapping):
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        pat = re.compile(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", re.M)
        body = pat.sub("", body)
    additions = ""
    for en, zh in mapping.items():
        additions += "\n    %r: %r," % (en, zh)
    return src[:start] + body.rstrip("\n") + additions + "\n" + src[end:]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    n = 0
    for it in data.get("items", []):
        t = it.get("title")
        if t in FIXES:
            zh_t, zh_s = FIXES[t]
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            n += 1

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES",
                             {en: zh_t for en, (zh_t, _) in FIXES.items()})
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES",
                             {en: zh_s for en, (_, zh_s) in FIXES.items()})
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    report.main()
    print("[fix_0200_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
