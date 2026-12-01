# -*- coding: utf-8 -*-
"""2026-12-01 18:00 例行巡检：定稿本轮新增 3 条 NLLB 机翻缺陷。

典型问题：Veridox 音译成「韦里多克斯」且「种子/工作场所」用词生硬；
Hetzner「欧盟主机/使用价格的服务」不符合技术新闻惯例；
Markel「Marine War Underwriting」被误译为「海军战争承载」，属严重语义错误。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表 + 报告。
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
    "Veridox Raises $6.5M Seed to Build AI Fraud Investigation Workspace": (
        "Veridox 获 650 万美元种子轮融资，打造 AI 欺诈调查工作平台",
        "PXN Ventures 于 2026 年 12 月 1 日宣布，总部位于英国的 Veridox 已完成 650 万美元"
        "种子轮融资，用于扩展其 AI 欺诈调查业务。资金将用于商业团队招聘、协作式调查工作平台"
        "建设以及国际扩张。本轮由 NPIF II – PXN Equity Finance 领投，该基金由 PXN Ventures "
        "管理，属于「北方动力投资基金 II」（Northern Powerhouse Investment Fund II）的一部分。",
    ),
    "Hetzner Launches EU-Hosted Inference API With Zero Data Retention": (
        "Hetzner 推出欧盟托管推理 API，零数据留存",
        "Hetzner 于 2026 年 12 月 1 日宣布，其推理 API（Inference API）已从 2026 年 8 月的"
        "试验项目转为正式商用产品，首批上线四款开放权重模型。这项按用量计费的服务完全运行在"
        " Hetzner 位于欧洲的数据中心内，不会永久存储提示词或响应内容，也不会将其用于模型训练。"
        "首批模型阵容包括 GLM 5.3、GLM 5.3 Flash、Aleph Alpha 的 Kolibri 1，以及嵌入模型 BGE M3。",
    ),
    "Markel Insurance Launches AI Agent for Marine War Underwriting": (
        "Markel 保险推出面向海运战争险承保的 AI 智能体",
        "Markel Group 旗下保险业务板块 Markel Insurance 于 2026 年 12 月 1 日宣布推出"
        "「海运战争险违约智能体」（Marine War Breach Agent）。当地缘政治事件影响既定航运路线时，"
        "该 AI 系统会为专业承保人汇总信息，协助其审核违约请求。",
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

    print("[fix_1800_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
