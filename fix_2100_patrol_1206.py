# -*- coding: utf-8 -*-
"""2100 例行巡检：人工定稿两条 NLLB 机翻硬伤。

1) The Decoder / Riemann proof：NLLB 把 Riemann 译成「里曼」、proof 译成
   「证据」、prize 译成「付出代价」、unhurried 译成「不急性」。
2) Wired / Tidal：NLLB 把 Tidal 在同一条目内译成「泰达尔」和「潮」，
   slop 译成「音乐节奏」。

只回写这两条的覆盖表与 data/news.json，再重生成报告。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))

FIXES = {
    'Clay Mathematics Institute calls the Riemann proof "a moment of enormous historic significance" but won\'t pay until humans understand it': (
        "克莱数学研究所称黎曼猜想证明是「具有重大历史意义的时刻」，但等人类理解后才会颁奖",
        "克莱数学研究所称，Anthropic 研究员 Levent Alpöge 对黎曼猜想的形式化验证证明具有历史意义，"
        "但暂不颁发 100 万美元奖金。研究所表示，数学家也必须理解并接受这一证明，"
        "并将评审过程描述为具有「从容不迫的性质」。",
    ),
    "Tidal Is Building a Safe Haven From AI Music Slop": (
        "Tidal 打造净土，抵制 AI 音乐垃圾内容",
        "Tidal 即将从平台清除 2900 万首 AI 生成歌曲，并禁止今后上传此类内容。"
        "此举旨在安抚艺术家和听众。",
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
    # 新条目尚未进入覆盖表，直接写入，保证重启与下一轮抓取后定稿不回退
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
print("fix_2100_patrol_1206: 人工定稿回填条目数 =", n)
