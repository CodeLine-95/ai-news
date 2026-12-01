# -*- coding: utf-8 -*-
"""2026-12-01 09:00 例行巡检：定稿本轮新增 2 条 NLLB 机翻缺陷。

问题包括：术语错译（orchestration layer→管弦乐层、pilots→飞行员、
legacy applications→遗产应用、lattice→拉蒂斯/网格、hardness reductions→硬度降低、
formalization→正式化）以及由此导致的整段语义不通。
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
    "IBM’s watsonx Orchestrate and AWS aim to move AI agents from pilots into production": (
        "IBM watsonx Orchestrate 与 AWS 联手推动 AI 智能体从试点走向生产",
        "企业 AI 的竞争早已越过模型比拼阶段。更难的问题在于将智能体、遗留应用和实时数据作为一个整体系统来运行。"
        "随着企业把试点项目转为日常运营，IBM 的 watsonx Orchestrate 等编排层正在承担这项工作。",
    ),
    "Anthropic’s Claude Discovers Lattice Algorithms With Practical Limits": (
        "Anthropic 的 Claude 发现格算法，但指出其实际适用性有限",
        "Anthropic 于 2026 年 11 月 30 日发布了四篇关于格问题与基于格的密码学的论文，并附有一份由 AI 编写的 Lean 4 形式化证明。"
        "研究提出了新的量子算法和困难性归约，但指出这些算法对于 ML-KEM 和 ML-DSA 密码标准的参数集并不实用。"
        "据该代码仓库介绍，这些发现由 Anthropic 内部的一个研究型 Claude 模型得出，形式化证明则由 AI 模型完成。",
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

    print("[fix_0900_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
