# -*- coding: utf-8 -*-
"""2026-12-01 17:00 例行巡检：定稿本轮新增 3 条 NLLB 机翻缺陷。

典型问题：Interhuman→「人际关系」、India leads→「印度领先了…轮」、
DoorDash 标题语序颠倒且摘要结尾残留英文问句。沿用既有策略：人工定稿写入
data JSON + data 覆盖表 + 代码层覆盖表 + 报告。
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
    "Interhuman launches Inter-2 Deep, an AI model that explains how it reads social signals": (
        "Interhuman 推出 Inter-2 Deep：一款解释如何读取社交信号的 AI 模型",
        "丹麦社交智能初创公司 Interhuman AI ApS 今日推出 Inter-2 Deep——一款新型视听人工智能模型，"
        "据称能识别犹豫、自信和参与度等社交信号。该公司表示，该模型的独特之处在于它会解释"
        "每一项判断背后的依据。",
    ),
    "India leads Soket’s $27M round after VCs balked at its AI model ambitions": (
        "风投对其 AI 模型野心却步后，印度资本领投 Soket 2700 万美元融资",
        "Soket AI 已在洽谈筹集逾 2 亿美元资金，其目标是在 2027 年开发出万亿参数人工智能模型。",
    ),
    "DoorDash AI Team Cuts LLM Search Costs 98% With an MCP Search Gateway": (
        "DoorDash AI 团队借助 MCP 搜索网关将 LLM 搜索成本降低 98%",
        "DoorDash 工程师公开了如何将 LLM 网页搜索成本降低逾 98%：其方案 DoorDash 解耦搜索接地"
        "（DSG）把网页搜索从模型提供商的 API 中剥离，改为在兼容模型上下文协议（MCP）的共享网关后运行。"
        "在 DoorDash 的生产查询意图工作负载中，DSG 的准确率与原生搜索持平或略胜。"
        "要点：1 个 MCP 兼容网关、5 个可插拔搜索服务商（另可选原生搜索）；运行于 DoorDash 内部 "
        "GenAI 平台，可置于任意推理模型之前；未开源，硬件配置未披露；生产环境与原生搜索持平，"
        "公开问答基准接近原生——在 7,988 条零售查询上以 93.90% 对 93.40% 略胜，"
        "成本为每千次 0.110 美元对 7.90 美元。",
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

    print("[fix_1700_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
