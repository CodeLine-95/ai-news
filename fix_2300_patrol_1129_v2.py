# -*- coding: utf-8 -*-
"""23:00 巡检：定稿 23:00 整点抓取新增条目的 NLLB 机翻硬伤。

本轮（2026-11-29 23:00）数据从 2932 增至 2935 条，新增 3 条中有 1 条
标题语义完全崩坏（Trella「pre-Series C / profitability」被译成
「C 系列报告后的利能力」），另 2 条有明显机翻腔与摘要末尾重复标题。
人工定稿后回写 data 与 JSON 覆盖表，再运行 scripts/regen_overrides.py
同步到代码层（manual_overrides.py 随发布生效）。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = [
    (
        "Trella Secures $22M Pre-Series C After Reporting Profitability",
        "Trella 在报告实现盈利后获得 2200 万美元 C 轮前融资",
        "埃及物流科技公司 Trella 于 2026 年 11 月 29 日宣布，已完成 2200 万美元的 C 轮前融资，"
        "用于扩大其在埃及、沙特阿拉伯和阿联酋的货运网络与数字物流能力，并继续发展其企业物流软件业务 "
        "Bosla。Beltone Venture Capital 与 Verod-Kepple Africa Ventures 联合领投，"
        "RAED Ventures 与马士基（Maersk）参投。Bosla 为这轮融资增添了 AI 软件属性。",
    ),
    (
        "Philosopher Thomas Nagel calls the idea of AI consciousness \"just ridiculous\"",
        "哲学家托马斯·纳格尔称 AI 具有意识的说法「简直荒谬」",
        "美国哲学家托马斯·纳格尔（Thomas Nagel）以《这像一只蝙蝠吗？》一文闻名，"
        "他把任何将意识归因于 AI 系统的说法称为「简直荒谬」。这位 89 岁的老人认为 "
        "Anthropic 对 Claude 福祉的关切「完全愚蠢」。他主张，数据中心与生物神经系统毫无共同之处，"
        "因此语言模型不可能具有内在视角。",
    ),
    (
        "Climate AI in 2027: Buyers Will Demand Proof of Net Environmental Benefit",
        "2027 年气候 AI：买家将要求净环境效益证明",
        "一家公司让每项 AI 任务更节能，然后运行更多任务；另一家公司降低了建筑电费，"
        "却无法解释其中多少变化来自较温和的天气。两者都能给出亮眼的百分比，"
        "但任何百分比都无法回答气候问题。到 2027 年，关于 AI 的环境声明将面临更严苛的对比——"
        "与「如果没有该干预的世界」相比，才能揭示真正的效益。",
    ),
]


def main():
    for path, idx in ((T_JSON, 1), (S_JSON, 2)):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = False
        for fix in FIXES:
            en, val = fix[0], fix[idx]
            if d.get(en) != val:
                d[en] = val
                changed = True
                print("[fix2300] 覆盖表更新:", os.path.basename(path), "|", en[:55])
        if changed:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=2)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        for en, zh_title, zh_summary in FIXES:
            if it.get("title") == en:
                it["title_zh"] = zh_title
                it["summary_zh"] = zh_summary
                it["translated"] = True
                it["method"] = "nllb+manual"
                hit += 1
                print("[fix2300] 已回写:", en[:60])
    if hit:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("[fix2300] 已回写 news.json，命中条目:", hit)
    else:
        print("[fix2300] 未命中条目，请检查标题是否变化")


if __name__ == "__main__":
    main()
