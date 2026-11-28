# -*- coding: utf-8 -*-
"""23:00 巡检：定稿本轮 3 条 NLLB 机翻硬伤。

本轮新增 3 条，其中 3 条存在明显质量问题：
1. Terence Tao 被音译成「特伦斯·塔奥/特伦斯·陶」（学界通用名为陶哲轩），
   toxic waste 译成「毒废物」，摘要尾部还混入文章标题重复。
2. homegrown models 被误译成「家用模式」，语义完全颠倒。
3. tutor 被直译成「导师」，末句被截断成「有用反」。

本脚本把人工定稿合并进 data/ 的 JSON 覆盖表并回填 news.json，
随后由 regen_overrides.py 同步到代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")
SUFFIX = ".bak.2300patrol1128"

FIXES = [
    {
        "prefix": 'Terence Tao sees AI ushering in "Big Math,"',
        "title_zh": "陶哲轩：AI 正在开启「大数学」，但他称科技巨头的证明是「有害垃圾」",
        "summary_zh": (
            "陶哲轩在 Hard Fork 播客上阐述了「大数学」愿景：人类与 AI 组队系统梳理数千个问题，"
            "而不是各自为战。他把大型科技公司给出的 AI 证明称为「有害垃圾」——模型能解题，"
            "却解释不了结果。他期待一种新的分工：AI 先给出粗略解法，人类再把它放进语境、判断其意义。"
        ),
    },
    {
        "prefix": "Sakana AI’s CEO says its homegrown models",
        "title_zh": "Sakana AI CEO：自研模型的意义不止于日本国家安全",
        "summary_zh": "Sakana AI 希望通过本土自研的 AI 模型提升日本的产业竞争力。",
    },
    {
        "prefix": "AI Tutoring in 2027: Startups Will Have to Prove Students Learn More",
        "title_zh": "2027 年 AI 辅导：初创公司必须证明学生真的学得更多",
        "summary_zh": (
            "学生做完题、关掉辅导工具，随即遇到一道略有不同的题——接下来发生什么，"
            "才是真正的教育考验。先前的答案可能说明他真的理解了，也可能只是一个能力很强的系统"
            "替他想了大部分。到 2027 年，AI 辅导必须更关注「第二个时刻」。机会很大："
            "让更多学习者获得耐心的练习和有用的反馈。"
        ),
    },
]


def merge(path, updates, suffix):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    shutil.copyfile(path, path + suffix)
    before = len(data)
    data.update(updates)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("[fix] %s: %d -> %d" % (os.path.basename(path), before, len(data)))


def main():
    with open(NEWS, "r", encoding="utf-8") as f:
        news = json.load(f)
    items = news.get("items", [])
    title_updates = {}
    summary_updates = {}
    total_hits = 0
    shutil.copyfile(NEWS, NEWS + SUFFIX)

    for fix in FIXES:
        hits = [it for it in items if (it.get("title") or "").startswith(fix["prefix"])]
        if not hits:
            raise SystemExit("[fix] 未找到目标条目，终止: " + fix["prefix"])
        en = hits[0]["title"].strip()
        print("[fix] 目标: %s" % en)
        title_updates[en] = fix["title_zh"]
        summary_updates[en] = fix["summary_zh"]
        for it in hits:
            it["title_zh"] = fix["title_zh"]
            it["summary_zh"] = fix["summary_zh"]
            it["translated"] = True
            it["method"] = "nllb+manual"
            total_hits += 1

    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False, indent=2)
    merge(T_JSON, title_updates, SUFFIX)
    merge(S_JSON, summary_updates, SUFFIX)

    import report
    report.main()
    print("[fix] 已回填 %d 条并重建摘要报告" % total_hits)


if __name__ == "__main__":
    main()
