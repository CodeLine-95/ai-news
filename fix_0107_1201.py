# -*- coding: utf-8 -*-
"""01:07 补充定稿：01:04 调度轮次新增 2 条中的品牌误译（HiddenLayer→隐藏层）。"""
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "HiddenLayer Adds Agent Skills Governance and Runtime Policy Tools": (
        "HiddenLayer 新增智能体技能治理与运行时策略工具",
        "HiddenLayer 于 2026 年 11 月 30 日宣布扩展其 AI 安全平台，推出技能治理（Skills Governance）、项目（Projects）、"
        "增强的运行时安全策略管理、Databricks 集成，以及与 NVIDIA NeMo Guardrails 的集成工作。"
        "此次更新面向 AI 智能体能够访问工具、检索数据、与应用交互并采取自动操作的企业。"
        "技能治理帮助组织发现智能体具备的能力，并评估潜在安全风险。",
    ),
    "New AI-driven chemistry discovery points the way to ‘alien science’": (
        "AI 驱动的化学新发现，为「异星科学」指明方向",
        "Google 与 Molecule.one 利用 AI 发现了一种具有商业价值的化学反应，"
        "展示了自动化实验室颠覆从药物发现到材料科学等一切领域的潜力。",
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
        if it.get("title") in FIXES:
            zh_t, zh_s = FIXES[it["title"]]
            it["title_zh"], it["summary_zh"] = zh_t, zh_s
            it["translated"], it["method"] = True, "nllb+manual"
            n += 1
    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)
    with open(PY_FILE, "r", encoding="utf-8") as f:
        src = f.read()
    src = upsert_py_dict(src, "TITLE_OVERRIDES", {e: v[0] for e, v in FIXES.items()})
    src = upsert_py_dict(src, "SUMMARY_OVERRIDES", {e: v[1] for e, v in FIXES.items()})
    with open(PY_FILE, "w", encoding="utf-8") as f:
        f.write(src)
    import report
    report.main()
    print("[fix_0107_1201] 已定稿 %d 条" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
