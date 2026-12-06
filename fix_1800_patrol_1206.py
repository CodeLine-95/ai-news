# -*- coding: utf-8 -*-
"""1800 例行巡检：人工定稿两条 NLLB 机翻硬伤。

1) The Decoder / Poincare 猜想：NLLB 把 proof 译成「证据」、close a chapter
   译成「关闭一个章节」、disproved 译成「驳斥」、Poincare 译成「普因卡尔」。
   这是数学史重大事件，按原文人工定稿。
2) The Decoder / Ai2 mini-internet：NLLB 把机构名 Ai2 译成「艾 2」、
   live web 译成「直播网」，按原文人工定稿。

写回 JSON 覆盖表与 data/news.json，再重生成报告，避免线上回退。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

T1 = "An OpenAI model could close a chapter in mathematics spanning more than a century if its claimed proof holds up"
T1_ZH = "若证明成立，OpenAI 模型或将终结一个跨越百余年的数学悬案"
S1_ZH = (
    "据报道，OpenAI 的一个 AI 模型推翻了广义庞加莱猜想——又一个千禧年大奖难题。"
    "其中一种证明思路已用形式化语言 Lean 完成验证。Anthropic 研究员 Levent Alpöge "
    "似乎也取得了相似结论。"
)

T2 = "A fake mini-internet built for under $20 can train AI research tools that outperform systems trained on the live web"
T2_ZH = "造价不到 20 美元的仿制微型互联网，可训练出优于真实网络训练系统的 AI 研究工具"
S2_ZH = (
    "艾伦人工智能研究院（Ai2）在一个搭建成本仅 17.52 美元的搜索环境中训练了 DR Tulu 2 "
    "研究智能体，而无需付费调用商业搜索 API。这个仅有 40 亿参数的智能体，在 10 项测试中有 "
    "9 项击败了规模更大的开源对手，最终紧随规模约为其 100 倍的 Qwen3.5-397B 之后。"
)

FIXES = {T1: (T1_ZH, S1_ZH), T2: (T2_ZH, S2_ZH)}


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
print("fix_1800_patrol_1206: 覆盖表已更新，回填条目数 =", n)
