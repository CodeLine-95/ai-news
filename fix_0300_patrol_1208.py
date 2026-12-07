# -*- coding: utf-8 -*-
"""2026-12-08 03:00 例行巡检：本轮后台抓取新增 5 条，NLLB 机翻硬伤人工定稿。

修复重点：Cohere 误译为「科赫」、Transcribe 2 误译为「转录 2」、
NVIDIA 误译为「纳维迪亚」、Interoperable Context 误译为「互操作文本/环境」、
dry run / dress rehearsal 误译为「干燥的运行 / 穿着的演习」等。
流程：回填 news.json + JSON 覆盖表，经 scripts/regen_overrides.py 固化为代码层，
最后调用 report.py 重生成摘要报告。
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "OpenAI Commits to Interoperable Context Standards for AI Agents":
        "OpenAI 承诺支持 AI 智能体互操作上下文标准",
    "More US companies are blaming AI for layoffs, though economic conditions remain the top driver":
        "更多美国企业将裁员归咎于 AI，尽管经济状况仍是首要原因",
    "Cohere's Transcribe 2 tops open-weight speech recognition benchmarks":
        "Cohere 的 Transcribe 2 登顶开放权重语音识别基准",
    "AI\u2019s cryptography scare exposed a communication problem that isn\u2019t going away":
        "AI 引发的密码学恐慌暴露了挥之不去的沟通问题",
    "Nvidia, Microsoft, and OpenAI team up to connect AI agents":
        "NVIDIA、微软与 OpenAI 联手打通 AI 智能体",
}

SUMMARY_FIX = {
    "OpenAI Commits to Interoperable Context Standards for AI Agents":
        "OpenAI、Notion、微软与 NVIDIA 于 2026 年 12 月 7 日发表联合信，承诺制定标准，让客户能够在不同 AI 智能体之间携带信息与指令。「互操作上下文」（Interoperable Context）倡议既是一项标准承诺，也邀请各方加入工作组，同时明确将该提案限定为特定形式的信息，而非所有类型的智能体数据。",
    "More US companies are blaming AI for layoffs, though economic conditions remain the top driver":
        "据 Challenger, Gray & Christmas 统计，2026 年 11 月美国雇主将近 2.1 万个计划裁员归因于 AI，高于 10 月的 1,265 个。这一数字看似惊人，但 2025 年底的一项调查显示，59% 的人力资源负责人承认，他们刻意夸大了 AI 在裁员中的作用，因为相比削减成本，利益相关者更愿意接受这种解释。",
    "Cohere's Transcribe 2 tops open-weight speech recognition benchmarks":
        "随着 Transcribe 2 与 Transcribe 2 Nano 的发布，Cohere 推出了两款用于自动语音识别（ASR）的开放权重新模型。",
    "AI\u2019s cryptography scare exposed a communication problem that isn\u2019t going away":
        "密码学通过将银行信息、国家机密等敏感数据隐藏在极其复杂的数学运算之后来保护它们——运行正常时，人们几乎不会注意到它的存在。但上周，它似乎成了 AI 圈内人人都谈的话题。一系列由 AI 驱动的突破，为 AI 领导者长期警告的那类危机提供了一次预演。当 AI 威胁到我们都依赖的东西时，业界与美国政府能否与公众良好沟通？从这场彩排来看，结果是一场灾难。MIT 计算机科学教授 Vinod Vaikuntanathan 坐在前排见证了这一切。这场风波的起点是他在 11 月于 MIT 主办的一场闭门会议，会上密码学领域的顶尖研究人员讨论了 Anthropic 发来的新研究。",
    "Nvidia, Microsoft, and OpenAI team up to connect AI agents":
        "据彭博社此前报道，OpenAI、NVIDIA、微软与 Notion 正支持一项新倡议，旨在跨平台连接 AI 智能体。在周一发布的公告中，这些公司承诺采用新的及现有的「互操作上下文」（Interoperable Context）标准，使不同 AI 智能体之间能够共享技能、插件与指令。声明称：「展望未来，我们这些构建智能体与上下文系统的公司，承诺扩大对互操作上下文标准的支持。在标准已经存在的地方，我们将采用并扩展它们；在尚不存在的地方，我们将随 AI 的发展共同制定。」",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            it["method"] = "manual_patrol_0300_1208"
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("news.json 回填定稿 %d 条" % applied)

    regen = os.path.join(BASE, "scripts", "regen_overrides.py")
    if os.path.exists(regen):
        r = subprocess.run([sys.executable, regen], cwd=BASE,
                           capture_output=True, text=True)
        print("regen_overrides:", r.stdout.strip()[-300:], r.stderr.strip()[-200:])
    else:
        print("regen_overrides.py 不存在，跳过固化")

    rp = os.path.join(BASE, "report.py")
    r = subprocess.run([sys.executable, rp], cwd=BASE,
                       capture_output=True, text=True)
    print("report.py:", r.stdout.strip()[-300:], r.stderr.strip()[-200:])


if __name__ == "__main__":
    main()
