# -*- coding: utf-8 -*-
"""2026-12-15 09:30 例行巡检：定稿本轮整点窗口新增的 2 条 NLLB 机翻硬伤。

新增条目（iso 08:46 / 09:14）：
  1. TechCrunch  Oracle thumbs its nose at AI bears, says its 'fully funded' through 2030 for its AI build out
  2. Unite.AI     Thinking Machines Lab Adds Zero-Mismatch RL Training to Tinker

NLLB 直译硬伤：
  - "thumbs its nose at AI bears" 被译成「向人工智能熊指着鼻子」，
    语义应为「蔑视/嘲讽唱衰 AI 的空头」；
  - "Tinker" 被误译成「声」（作为平台/产品名应保留）；
  - "zero trainer-sampler mismatch" 被译成「零错误的 RL 训练」，丢失关键术语。

定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Oracle thumbs its nose at AI bears, says its ‘fully funded’ through 2030 for its AI build out": {
        "title": "Oracle 无视唱衰 AI 的空头，称其 AI 建设资金已获充足保障直至 2030 年",
        "summary": "尽管外界对 AI 资本开支多有质疑，Oracle 表示其 AI 基础设施建设资金已获得充分保障，可支撑到 2030 年。不过，该公司尚未履行的剩余履约义务也反映出资本支出与营收之间的差距。",
    },
    "Thinking Machines Lab Adds Zero-Mismatch RL Training to Tinker": {
        "title": "Thinking Machines Lab 为 Tinker 新增零失配强化学习训练",
        "summary": "Thinking Machines Lab 于 2026 年 12 月 14 日宣布，Tinker 用户现在可以零训练器—采样器失配的方式训练大多数受支持的模型，且无需额外费用。这项名为 KL0 的能力使训练器与采样器的输出按位完全一致，从而在双方使用相同输入和权重时，确保每个 token 的对数概率完全相同。Thinking Machines 表示，该功能对吞吐量的影响几乎可以忽略。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))
    print("覆盖表规模：标题 %d / 摘要 %d" % (len(titles), len(summaries)))


if __name__ == "__main__":
    main()
