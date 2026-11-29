# -*- coding: utf-8 -*-
"""08:00 例行巡检：人工定稿 1 条 NLLB 误译。

本轮 08:00 整点抓取新增条目：
  ML Mastery《Long-Context Inference》
  译文把 Chunked Prefill 译成「碎片预填」、Long-Lived KV State 译成「长生 KV 状态」、
  Selecting Useful Context 译成「选择有用文本的成本」，且把数学公式
  $N \\times N$ 破坏成「$Ntimes \\ N$」，属术语与公式双重硬伤。

固化三层（与既有巡检惯例一致）：
  1) data/news.json 内条目直接回填
  2) data/titles_override.json / data/summaries_override.json（JSON 层）
  3) scripts/regen_overrides.py 同步到 manual_overrides.py（代码层）
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

FIXES = [
    {
        "match": "Long-Context Inference",
        "title_zh": "长上下文推理",
        "summary_zh": (
            "概览 本文分为四部分：• 长上下文的成本 • 分块预填充（Chunked Prefill） "
            "• 长生命周期 KV 状态的管理 • 筛选有用上下文。「长上下文的成本」一节指出："
            "对于包含 $N$ 个 token 的提示词，若要执行完整的因果注意力，预填充阶段需要"
            "计算一个 $N \\times N$ 得分矩阵的三角部分。"
        ),
    },
]


def main():
    with open(os.path.join(DATA, "news.json"), encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"] if isinstance(db, dict) else db

    tpath = os.path.join(DATA, "titles_override.json")
    spath = os.path.join(DATA, "summaries_override.json")
    tov = json.load(open(tpath, encoding="utf-8")) if os.path.exists(tpath) else {}
    sov = json.load(open(spath, encoding="utf-8")) if os.path.exists(spath) else {}

    changed = 0
    for fx in FIXES:
        hit = None
        for it in items:
            if fx["match"].lower() in (it.get("title") or "").lower():
                hit = it
                break
        if not hit:
            print("MISS:", fx["match"])
            continue
        en = hit["title"]
        hit["title_zh"] = fx["title_zh"]
        hit["summary_zh"] = fx["summary_zh"]
        hit["translated"] = True
        hit["method"] = "nllb+manual"
        tov[en] = fx["title_zh"]
        sov[en] = fx["summary_zh"]
        changed += 1
        print("fixed:", hit.get("date"), hit.get("time"), en)

    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(tov, f, ensure_ascii=False, indent=2)
    with open(spath, "w", encoding="utf-8") as f:
        json.dump(sov, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DATA, "news.json"), "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print("changed:", changed, "/", len(FIXES))


if __name__ == "__main__":
    main()
