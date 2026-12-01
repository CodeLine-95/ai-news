# -*- coding: utf-8 -*-
"""2026-12-01 08:00 例行巡检：定稿 08:00 整点抓取新增的机翻硬伤。

问题包括：品牌/机构误译（Headline Asia→亚洲头条、Copilot→Copilot 员、
Anthropic→人类）、术语硬伤（round→赛程、Series A→一系列 A 投资、
model is rarely the bottleneck→模型很少是瓶、bare-bones→赤骨）、
句读错乱（Hewlett Packard Enterprise Co. s 断句）等。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，
并重新生成摘要报告，使报告与网站数据一致。
"""
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "Satelyx closes Headline Asia-led round to bring a Raspberry Pi-style model to space": (
        "Satelyx 完成 Headline Asia 领投的融资，将把 Raspberry Pi 风格开发模型送上太空",
        "太空基础设施初创公司 Satelyx Holdings Ltd. 今日宣布，已完成由 Headline Asia 领投、金额未披露的战略投资轮，用于支持其将 Raspberry Pi 风格的开发模型送入太空的计划。该公司总部位于英国。",
    ),
    "AI-optimized processor startup Nuvacore to raise $200M+ in funding": (
        "AI 优化处理器初创公司 Nuvacore 拟融资超 2 亿美元",
        "Nuvacore Inc. 是一家为数据中心开发中央处理器的初创公司，正在敲定一轮规模预计超过 2 亿美元的融资。Coatue 领投本轮 A 轮融资。Nuvacore 今日表示，Arm Holdings plc 预计也将参投。",
    ),
    "Demo isn’t production: Why Elastic is moving to the center of the AI agent stack": (
        "演示不等于生产：Elastic 为何走向 AI 智能体技术栈的核心",
        "将 AI 智能体投入生产的企业发现，模型很少是瓶颈。更难的问题是访问和管理企业数据，这正推动 Elasticsearch 等搜索技术走向 AI 技术栈的核心。企业数据分散在数据库、应用程序和各种云中，智能体需要快速、准确地访问这些数据。",
    ),
    "From copilots to autonomous agents: HPE and Deliverance AI build in governance": (
        "从副驾驶到自主智能体：HPE 与 Deliverance AI 内建治理机制",
        "趋势正从人工智能助手转向能够自主行动且受治理约束的 AI 智能体。惠普企业公司（Hewlett Packard Enterprise Co.）的 Agentic Knowledge Solution 在 Deliverance AI Ltd. 支持下，向促成复杂的智能体工作流迈出重要一步。该解决方案使智能体能够执行多步骤操作，同时始终受组织策略的严格治理。",
    ),
    "A mystery cybersecurity paper is sowing panic in the AI world": (
        "一篇神秘的网络安全论文在 AI 圈引发恐慌",
        "周日凌晨（或周六深夜），Anthropic 软件工程师 Steve Weis 在 X 上发布了一条隐晦消息：「密码学事件审查组」，并附上一个简陋网站的链接。该网站列出了来自斯坦福、MIT 和 IBM Research 等机构的「一组密码学家」，他们的目标是应对该领域的进展，包括如何披露当今加密方法中重大「突破」。除此之外，唯一的额外信息只是一个指向尚未发布声明的占位链接。尽管这条帖子提供的信息极少，但其影响却呈爆炸式扩散。",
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

    import report
    report.main()

    print("[fix_0800_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
