"""2026-12-12 21:00 例行巡检修复脚本（确定性，不加载模型）。

将本轮 3 条新增资讯的人工定稿合并进三层覆盖表：
  1) data/titles_override.json、data/summaries_override.json（data 层）
  2) manual_overrides.py（代码层，随发布生效，防止部署端持久卷回退）
随后回填 data/news.json 并重建摘要报告。

当前抓取周期已结束（下一轮 22:00），可安全写 data/news.json。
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

sys.path.insert(0, os.path.join(BASE, "data"))
from titles_fix_2100_1212 import TITLE_OVERRIDES      # noqa: E402
from summaries_fix_2100_1212 import SUMMARY_OVERRIDES  # noqa: E402


def _load(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception:
                pass
    return dict(default)


def _upsert_code_overrides(path, title_map, summary_map):
    """把新定稿以字典条目形式插入到 manual_overrides.py 的两个字典末尾。"""
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()

    def insert_into_block(src, var_name, mapping):
        m = re.search(r"^%s = \{$" % re.escape(var_name), src, re.M)
        if not m:
            raise RuntimeError("未找到字典 %s" % var_name)
        # 找到该字典的闭合 "}"（行首单列大括号）
        close = re.search(r"^\}$", src[m.end():], re.M)
        if not close:
            raise RuntimeError("未找到字典闭合 %s" % var_name)
        close_pos = m.end() + close.start()
        additions = []
        for k, v in mapping.items():
            additions.append("    %r: %r," % (k, v))
        block = "\n".join(additions) + "\n"
        return src[:close_pos] + block + src[close_pos:]

    src = insert_into_block(src, "TITLE_OVERRIDES", title_map)
    src = insert_into_block(src, "SUMMARY_OVERRIDES", summary_map)
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)


def main():
    titles = _load(OVERRIDE_FILE, {})
    summaries = _load(SUMMARY_OVERRIDE_FILE, {})

    new_t = {k: v for k, v in TITLE_OVERRIDES.items() if titles.get(k) != v}
    new_s = {k: v for k, v in SUMMARY_OVERRIDES.items() if summaries.get(k) != v}

    titles.update(new_t)
    summaries.update(new_s)
    with open(OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=1)
    with open(SUMMARY_OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=1)

    # 代码层覆盖：只插入尚未存在的键，避免重复条目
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
        if not en:
            continue
        if en in TITLE_OVERRIDES:
            v = translate._fix_cjk_latin_spacing(TITLE_OVERRIDES[en])
            if it.get("title_zh") != v:
                it["title_zh"] = v
                it["translated"] = True
                it["method"] = "manual"
                applied_t += 1
        if en in SUMMARY_OVERRIDES:
            v = translate._fix_cjk_latin_spacing(SUMMARY_OVERRIDES[en])
            if it.get("summary_zh") != v:
                it["summary_zh"] = v
                it["translated"] = True
                applied_s += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    report.main()

    print("新增标题定稿:", len(new_t), "新增摘要定稿:", len(new_s))
    print("回填标题:", applied_t, "回填摘要:", applied_s)
    print("代码层新增:", len(code_t), len(code_s))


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


if __name__ == "__main__":
    main()
