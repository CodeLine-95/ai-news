# -*- coding: utf-8 -*-
"""2026-12-13 05:00 例行巡检：定稿 04:50 整点窗口新增的 1 条 NLLB 机翻硬伤。

新增条目：TechCrunch《Google may have paused its work with data labeling startup Mercor》

NLLB 直译硬伤：
  - "ostensibly unrelated"（表面上无关）被译为「显然无关」——语义反转；
  - 专有公司名 "Mercor" 被音译为「默科」，与标题中的 Mercor 不一致；
  - "data labeling startup" 译为「数据标签创业公司」，行业通用说法为「数据标注初创公司」。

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
    "Google may have paused its work with data labeling startup Mercor": {
        "title": "Google 可能暂停了与数据标注初创公司 Mercor 的合作",
        "summary": "这则消息表面上与针对 Mercor 中国业务的指控无关。",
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
