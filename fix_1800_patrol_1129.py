# -*- coding: utf-8 -*-
"""18 点巡检：定稿 2 条 NLLB 机翻硬伤（均涉及 OpenAI Codex）。

  1) 'Amateur astronomers use OpenAI Codex to spot possible new exoplanets
     in old NASA data'（17:35，本轮新增）：'Codex' 被误译为「编号」，
     'exoplanets' 应为「系外行星」。人工定稿修正产品名与术语。
  2) 'OpenAI Codex Review: It Fixed Every Bug I Threw at It'（历史条目）：
     译文「扔进的每一个错误」「繁的工作」「空白」等生硬错译，
     人工定稿为通顺中文。

写回 JSON 覆盖表与 data/news.json，再运行 scripts/regen_overrides.py
同步到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = [
    (
        "Amateur astronomers use OpenAI Codex to spot possible new exoplanets in old NASA data",
        "业余天文学家借助 OpenAI Codex 在 NASA 旧数据中发现了可能的新系外行星",
        "两名业余天文学家使用 OpenAI 的 AI 工具，在 NASA 太空望远镜的旧观测数据中搜寻新行星。"
        "一位专家独立确认了他们的两项发现，但目前尚不清楚那里是否真的存在行星。",
    ),
    (
        "OpenAI Codex Review: It Fixed Every Bug I Threw at It",
        "OpenAI Codex 评测：我抛给它的每个 Bug 它都修好了",
        "我搭建了一个简单的工具，想修掉一个一直没顾上的 bug，或者最终整理一张拖了一周的表——"
        "这并不难，只是有点繁琐，花了一个下午。如果你不会写代码，这件事根本做不成。"
        "这正是 OpenAI 推出 Codex 的意义所在。与一些 AI 编程工具不同，它不只是给出建议："
        "它会写文件、运行代码、做测试，甚至能在后台操作你其他的应用程序来完成工作。",
    ),
]


def main():
    for en, zh_title, zh_summary in FIXES:
        for path, val in ((T_JSON, zh_title), (S_JSON, zh_summary)):
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
            if d.get(en) != val:
                d[en] = val
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(d, f, ensure_ascii=False, indent=2)
                print("[fix_1800] 已更新覆盖表:", os.path.basename(path), "|", en[:50])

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
                print("[fix_1800] 已回写:", en[:60])
    if hit:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("[fix_1800] 已回写 news.json，命中条目:", hit)
    else:
        print("[fix_1800] 未命中条目，未改动数据")


if __name__ == "__main__":
    main()
