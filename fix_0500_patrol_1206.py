"""0500 巡检定点修复：把 4 条 Anthropic 误译的定稿写回三处数据源。

1) data/titles_override.json / data/summaries_override.json（持久卷覆盖表）
2) data/news.json（当前运行数据，立即生效）
3) 重新生成 AI资讯摘要.md
代码层定稿已在 manual_overrides.py 中固化，防止下轮抓取复发。
"""
import json
import os

import manual_overrides
import report

BASE = os.path.dirname(os.path.abspath(__file__))
TITLE_FILE = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_FILE = os.path.join(BASE, "data", "summaries_override.json")
DATA_FILE = os.path.join(BASE, "data", "news.json")

TARGET_IDS = {
    "00333832e983bb8836a9910c0714a2b7",
    "a14fb67adfe502cd2c540b509ba59266",
    "e4bb45878045e24af52356a48eaee9bf",
    "870ba9272c2fa82338d89f21508a1eb9",
    "79a3a7a048c1c8958541c17e03eb2c5e",  # Bitter Lesson / Freehand
    "9469a796275a08e4072be2b125e71785",  # 历史条目：Bitter Lesson 发明者
}


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(TITLE_FILE)
    summaries = load(SUMMARY_FILE)
    data = load(DATA_FILE)

    # 仅写入本次 4 个英文标题对应的定稿（从代码层覆盖表取值，保持单一权威来源）
    fixed = 0
    for it in data["items"]:
        if it.get("id") not in TARGET_IDS:
            continue
        en = it["title"]
        zh_t = manual_overrides.TITLE_OVERRIDES.get(en)
        zh_s = manual_overrides.SUMMARY_OVERRIDES.get(en)
        if zh_t:
            titles[en] = zh_t
            it["title_zh"] = zh_t
            it["translated"] = True
            it["method"] = "nllb+manual"
        if zh_s:
            summaries[en] = zh_s
            it["summary_zh"] = zh_s
        fixed += 1
        print("定稿:", en[:70], "->", it["title_zh"])

    save(TITLE_FILE, titles)
    save(SUMMARY_FILE, summaries)
    save(DATA_FILE, data)
    print(f"已回填 {fixed} 条，重生成报告 ...")
    report.main()
    print("DONE")


if __name__ == "__main__":
    main()
