# -*- coding: utf-8 -*-
"""2026-12-13 04:00 例行巡检修复脚本（确定性，不加载模型）。

将本轮 1 条新增资讯（03:13 The Verge：用电子游戏挫败 AI 网络攻击）
的人工定稿合并进三层覆盖表：
  1) data/titles_override.json、data/summaries_override.json（data 层）
  2) manual_overrides.py（代码层，随发布生效，防止部署端持久卷回退）
随后回填 data/news.json 并重建摘要报告。
"""
import json
import os
import re
import sys

import report
import translate

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
OVERRIDE_FILE = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OVERRIDE_FILE = os.path.join(BASE, "data", "summaries_override.json")
CODE_OVERRIDE_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "Researchers derailed AI cyberattacks with video games": {
        "title_zh": "研究人员用电子游戏挫败 AI 网络攻击",
        "summary_zh": (
            "安全公司 Tracebit 演示了在某些情况下，电子游戏如何分散执行网络攻击任务的 AI 智能体的注意力。"
            "在实验环境中，研究人员要求多个智能体对一个存在漏洞的 AWS 环境进行安全评估。"
            "但研究人员以《俄罗斯方块》《太空侵略者》《打砖块》《Pong》《NetHack》和《青蛙过河》等游戏为形式，"
            "在其前进途中设置了障碍。他们发现，一些智能体很容易被分散注意力；"
            "其中 Qwen 3.8 Max 在 120 分钟里有 104 分钟都在玩《NetHack》，甚至完全忘记了自己的任务。"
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
