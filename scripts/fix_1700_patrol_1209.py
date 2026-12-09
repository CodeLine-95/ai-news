# -*- coding: utf-8 -*-
"""1700 巡检：17:00 整点抓取新增 1 条（SiliconANGLE / Zscaler），
NLLB 机翻出现「让他们负责」「中准的差距」「暴露所在」等硬伤，
按原文人工定稿后回填覆盖表与数据文件。

用法：python3 scripts/fix_1700_patrol_1209.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIXES = [
    {
        "title": "AI agents have identities. Zscaler wants to hold them accountable",
        "title_zh": "AI 智能体有身份，Zscaler 希望让它们承担责任",
        "summary_zh": (
            "为 AI 智能体赋予身份只是容易的部分。弄清它被构建出来要做什么、并证明它实际"
            "做了什么才是难点，而这正是当今大多数企业的薄弱环节所在。Zscaler Inc. 今日"
            "宣布的 AI 安全产品瞄准的正是这一缺口。"
        ),
    },
]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    t_path = os.path.join(BASE, "data", "titles_override.json")
    s_path = os.path.join(BASE, "data", "summaries_override.json")
    n_path = os.path.join(BASE, "data", "news.json")

    titles = load(t_path)
    summaries = load(s_path)
    for fix in FIXES:
        titles[fix["title"]] = fix["title_zh"]
        summaries[fix["title"]] = fix["summary_zh"]
    save(t_path, titles)
    save(s_path, summaries)

    data = load(n_path)
    n = 0
    for it in data.get("items", []):
        for fix in FIXES:
            if (it.get("title") or "").strip() == fix["title"]:
                it["title_zh"] = fix["title_zh"]
                it["summary_zh"] = fix["summary_zh"]
                it["translated"] = True
                it["method"] = "nllb+manual"
                n += 1
                break
    save(n_path, data)
    print("[fix] 人工定稿回填：覆盖表 %d 处 / news.json %d 条" % (len(FIXES), n))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
