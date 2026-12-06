# -*- coding: utf-8 -*-
"""1300 例行巡检：人工定稿 Chronos-3 条目的 NLLB 机翻硬伤。

NLLB 把「时序模型」译成「时间系列模型」、「零样本」译成「零射击」、
「协变量」译成「变量」、「Bedrock」译成「贝德罗克」，并把 1.5B/25M 等
规模标识符翻译成容易误读的中文数字。这里按英文原文人工定稿，
写回 JSON 覆盖表与 data/news.json，再同步代码层覆盖表，避免线上回退。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

TITLE = "Amazon Releases Chronos-3, a 1.5B Time Series Model Steered by Text"
TITLE_ZH = "Amazon 发布 Chronos-3：由文本引导的 15 亿参数时序模型"
SUMMARY_ZH = (
    "Amazon 发布了 Chronos-3——其开放式时序基础模型家族的第三代。Chronos-3 是 Amazon "
    "推出的零样本预测模型，能够读取关于未来事件的纯文本备注。例如，一条关于复活节假期的"
    "文字说明，现在就能改变电力需求预测结果。开发者不再需要为历史数据中从未出现过的每个"
    "事件手动构造协变量。模型权重以 Apache 2.0 许可发布，共 5 种规模，参数量从 2500 万到 "
    "15 亿不等。TL;DR 规格：5 个模型——Tiny 2500 万、Mini 4600 万、Small 1.56 亿、"
    "Base 4.73 亿、Large 15 亿；上下文最长 32,768 步。运行要求：Tiny 与 Mini 面向 CPU "
    "和边缘设备；Small 适合多核 CPU 或 GPU；Base 与 Large 需要 GPU。文本引导额外需要一个 "
    "6 亿参数嵌入模型，并搭配 Amazon Bedrock 上的 Claude。性能：在 Amazon 的评测中，"
    "Large 在 fev-bench、GIFT-Eval 和 TIME 上均排名第一；即便 Tiny 也胜过 Chronos-2。"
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

t, s = load(t_path), load(s_path)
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
        it["translated"] = True
        it["method"] = "nllb+manual"
        n += 1
dump(n_path, d)

sys.path.insert(0, BASE)
import report  # noqa: E402
report.main()
print("fix_1300_patrol_1206: 覆盖表已更新，回填条目数 =", n)
