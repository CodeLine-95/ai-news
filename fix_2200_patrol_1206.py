# -*- coding: utf-8 -*-
"""2200 例行巡检：人工定稿两处 NLLB 机翻硬伤（历史条目，非本轮新增）。

1) MIT Tech Review / Riemann hypothesis：NLLB 把 Riemann 译成「里曼」、
   No. 1 problem 译成「第一问题」、Fields Medal 得主身份语句误译。
2) SiliconANGLE / on-ramp to AI：NLLB 把「on-ramp（接入通道/入口）」
   译成「道」，语义不通。

只回写这两条的覆盖表与 data/news.json，再重生成报告。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

FIXES = {
    "AI has helped crack the No. 1 problem in math. What now?": (
        "AI 助力攻克数学头号难题，然后呢？",
        "上周在英国议会大厦举行的一场会议上，剑桥大学数学家 Timothy Gowers 回顾了这样一则消息："
        "AI 公司 Anthropic 的数学家 Levent Alpöge 借助聊天机器人 Claude，帮助攻克了黎曼猜想——"
        "这或许是数学领域最著名的未解难题。Gowers 于 1998 年获得菲尔兹奖（数学界最负盛名的奖项）。"
        "「这是数学史上令人惊叹的时刻，」Gowers 说。然而，在经历了一个夏天的震惊与敬畏之后，"
        "他承认自己有些麻木：「这是个惊喜，但对我来说已经习以为常。」Gowers 说，现在的问题是下一步怎么办。"
        "Anthropic 和 OpenAI 一直在攻克越来越难的数学问题，显然是想为各自的模型赢得声誉。"
        "「因为黎曼猜想曾被视为头号……」",
    ),
    "CNCF data shows cloud native is the on-ramp to AI, and maintainers are paying the price": (
        "CNCF 数据显示：云原生是通向 AI 的入口，而维护者正在为此付出代价",
        "全球云原生开发者数量已突破 2100 万，但人数只能说明问题的一部分。"
        "人工智能正在改变这些开发者构建的内容，以及开源项目如何吸纳他们的贡献。"
        "最新研究正用数据量化这一转变。",
    ),
}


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
t, s, d = load(t_path), load(s_path), load(n_path)

for en, (zh_t, zh_s) in FIXES.items():
    t[en], s[en] = zh_t, zh_s

dump(t_path, t)
dump(s_path, s)

n = 0
for it in d["items"]:
    if it.get("title") in FIXES:
        zh_t, zh_s = FIXES[it["title"]]
        it["title_zh"], it["summary_zh"] = zh_t, zh_s
        it["translated"] = True
        it["method"] = "nllb+manual"
        n += 1
if n != len(FIXES):
    raise SystemExit("回填条目数与预期不符：%d != %d" % (n, len(FIXES)))
dump(n_path, d)

sys.path.insert(0, BASE)
import report  # noqa: E402
report.main()
print("fix_2200_patrol_1206: 人工定稿回填条目数 =", n)
