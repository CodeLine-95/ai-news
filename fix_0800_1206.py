# -*- coding: utf-8 -*-
"""0800 例行巡检：修复 Datasette Agent 条目的 NLLB 专名硬伤。

NLLB 把 Datasette 译成「数据集团 / 数据盘」，Advent 译成「到来日」。
这里人工定稿标题与摘要，并写回 JSON 覆盖表与 data/news.json，
随后由 scripts/regen_overrides.py 同步到代码层，避免线上回退。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

TITLE = "Datasette Agent - an AI assistant for analyzing data in SQLite (Datasette Advent Day 4)"
TITLE_ZH = "Datasette Agent：用于分析 SQLite 数据的 AI 助手（Datasette Advent Day 4）"
SUMMARY_ZH = (
    "本文通过一段视频介绍 Datasette Agent——这是 Datasette 的 AI 助手，"
    "可帮助分析和探索 SQLite 数据库中存储的数据。演示还展示了 Datasette Agent 与 "
    "Datasette Charts 的集成，包括让智能体为图表添加注释，以解释可视化数据中的一处缺口。"
    "视频使用 agent.datasette.io 预览实例录制，你可以用 GitHub 登录体验 Datasette Agent"
    "（登录只是为了防止滥用）。"
)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


FIXES = {
    TITLE: (
        TITLE_ZH,
        SUMMARY_ZH,
    ),
    "datasette-agent 0.6a0": (
        "datasette-agent 0.6a0 发布",
        "datasette-agent 0.6a0 发布：这是 Datasette Agent 的累积小修复版本。"
        "Datasette Agent 是我的 Datasette 智能体插件，可让你对自己的数据提问。",
    ),
}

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
print("fix_0800_1206: 覆盖表已更新，回填条目数 =", n)
