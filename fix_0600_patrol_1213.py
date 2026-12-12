# -*- coding: utf-8 -*-
"""2026-12-13 06:00 例行巡检修复脚本（确定性，不加载模型）。

将本轮 2 条新增资讯的人工定稿合并进三层覆盖表：
  1) data/titles_override.json、data/summaries_override.json（data 层）
  2) manual_overrides.py（代码层，随发布生效，防止部署端持久卷回退）
随后回填 data/news.json 并重建摘要报告。

两条均来自 Unite.AI，为 NLLB 直译硬伤：
  - 05:23 OpenAI/黎曼与 abc 猜想：conjecture→证据（语义错误）、Riemann→里曼（译名不统一）、
    commitment→承诺（应为 commit 提交）、result family→结果家庭（生硬）。
  - 05:16 Google/Mercor：把 Mercor / Forbes 误译为「美联社」（严重实体错译，且与 04:50
    TechCrunch 同一事件的既有定稿术语冲突），一起工作（应为「暂停合作」）。
"""
import json
import os
import re

import report
import translate

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
OVERRIDE_FILE = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OVERRIDE_FILE = os.path.join(BASE, "data", "summaries_override.json")
CODE_OVERRIDE_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "OpenAI Adds 12 Manuscripts Claiming Riemann and Abc Proofs": {
        "title_zh": "OpenAI 新增 12 份手稿，声称证明黎曼猜想与 abc 猜想",
        "summary_zh": (
            "在 2026 年 12 月 12 日的一次提交中，OpenAI 向其公共数学库新增了 12 份数学手稿及配套的 "
            "Lean 形式化证明，其中包括对广义黎曼猜想和 abc 猜想的所谓证明。此次更新将目录从 376 个"
            "成果族、736 份手稿扩充到 379 个成果族、748 份手稿；一个成果族会将相关论文归为一组，"
            "例如主结论、配套论证或替代性证明。"
        ),
    },
    "Google Reportedly Pauses Work With AI Training-Data Provider Mercor": {
        "title_zh": "据报道，Google 暂停与 AI 训练数据供应商 Mercor 的合作",
        "summary_zh": (
            "福布斯于 2026 年 12 月 11 日报道称，Mercor 最大客户之一 Google 已暂停与这家 AI 训练数据"
            "供应商的合作；该报道由 TechCrunch 于 2026 年 12 月 12 日转载。报道消息人士称，这一决定"
            "与 Mercor 在中国业务无关。Google 发言人拒绝置评，Mercor 方面也已获邀回应。报道称此举"
            "属于暂停，并未宣布终止双方关系。"
        ),
    },
}


def _load(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception:
                pass
    return dict(default)


def _upsert_code_overrides(path, title_map, summary_map):
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()

    def insert_into_block(src, var_name, mapping):
        m = re.search(r"^%s = \{$" % re.escape(var_name), src, re.M)
        if not m:
            raise RuntimeError("未找到字典 %s" % var_name)
        close = re.search(r"^\}$", src[m.end():], re.M)
        if not close:
            raise RuntimeError("未找到字典闭合 %s" % var_name)
        close_pos = m.end() + close.start()
        additions = ["    %r: %r," % (k, v) for k, v in mapping.items()]
        return src[:close_pos] + "\n".join(additions) + "\n" + src[close_pos:]

    src = insert_into_block(src, "TITLE_OVERRIDES", title_map)
    src = insert_into_block(src, "SUMMARY_OVERRIDES", summary_map)
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)


def _code_keys(path, var_name):
    import ast
    with open(path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == var_name:
                    try:
                        return set(ast.literal_eval(node.value).keys())
                    except Exception:
                        return set()
    return set()


def main():
    titles = _load(OVERRIDE_FILE, {})
    summaries = _load(SUMMARY_OVERRIDE_FILE, {})

    title_map = {k: v["title_zh"] for k, v in FIXES.items()}
    summary_map = {k: v["summary_zh"] for k, v in FIXES.items()}

    new_t = {k: v for k, v in title_map.items() if titles.get(k) != v}
    new_s = {k: v for k, v in summary_map.items() if summaries.get(k) != v}

    titles.update(new_t)
    summaries.update(new_s)
    with open(OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=1)
    with open(SUMMARY_OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=1)

    code_t = {k: v for k, v in new_t.items() if k not in _code_keys(CODE_OVERRIDE_FILE, "TITLE_OVERRIDES")}
    code_s = {k: v for k, v in new_s.items() if k not in _code_keys(CODE_OVERRIDE_FILE, "SUMMARY_OVERRIDES")}
    if code_t or code_s:
        _upsert_code_overrides(CODE_OVERRIDE_FILE, code_t, code_s)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", [])
    applied_t = applied_s = 0
    for it in items:
        en = (it.get("title") or "").strip()
        if not en or en not in FIXES:
            continue
        fix = FIXES[en]
        v = translate._fix_cjk_latin_spacing(fix["title_zh"])
        if it.get("title_zh") != v:
            it["title_zh"] = v
            it["translated"] = True
            it["method"] = "manual"
            applied_t += 1
        v = translate._fix_cjk_latin_spacing(fix["summary_zh"])
        if it.get("summary_zh") != v:
            it["summary_zh"] = v
            it["translated"] = True
            it["method"] = "manual"
            applied_s += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    report.main()

    print("新增标题定稿:", len(new_t), "新增摘要定稿:", len(new_s))
    print("回填标题:", applied_t, "回填摘要:", applied_s)
    print("代码层新增:", len(code_t), len(code_s))


if __name__ == "__main__":
    main()
