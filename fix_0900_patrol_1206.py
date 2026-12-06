# -*- coding: utf-8 -*-
"""0900 例行巡检：修复 datasette-llm 0.2a0 条目的 NLLB 专名硬伤。

NLLB 把 datasette 译成「数据组 / 数据盘 / 数据集」，且把技术标识符
datasette-llm、datasette llm 子命令译成中文，破坏可执行性。
这里人工定稿标题与摘要（版本号/命令保留原文），写回 JSON 覆盖表与
data/news.json，再由 scripts/regen_overrides.py 同步到代码层，避免线上回退。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

TITLE = "datasette-llm 0.2a0"
TITLE_ZH = "datasette-llm 0.2a0 发布"
SUMMARY_ZH = (
    "发布：datasette-llm 0.2a0。安装 Datasette Agent 时总会引入 datasette-llm 依赖，"
    "而它本身又依赖 LLM。datasette-llm 现在为 Datasette 增加一个 datasette llm 子命令，"
    "使所有标准 LLM 命令都可用。这意味着你可以用如下方式配置 API 密钥："
    "datasette llm keys set openai，然后粘贴密钥。以前你必须直接使用 LLM，"
    "但如果你通过 Homebrew 安装 Datasette，或用 uv tool install datasette "
    "加插件的方式安装，LLM 就不会出现在你的 $PATH 中。"
)

FIXES = {TITLE: (TITLE_ZH, SUMMARY_ZH)}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


t_path = os.path.join(BASE, "data", "titles_override.json")
s_path = os.path.join(BASE, "data", "summaries_override.json")
n_path = os.path.join(BASE, "data", "news.json")

t = load(t_path)
s = load(s_path)
for en, (zh_t, zh_s) in FIXES.items():
    t[en] = zh_t
    s[en] = zh_s
dump(t_path, t)
dump(s_path, s)

d = load(n_path)
n = 0
for it in d["items"]:
    if it.get("title") in FIXES:
        zh_t, zh_s = FIXES[it["title"]]
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["method"] = "nllb+manual"
        n += 1
dump(n_path, d)
print("fix_0900_patrol_1206: 覆盖表已更新，回填条目数 =", n)
