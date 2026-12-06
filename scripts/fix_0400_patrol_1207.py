# -*- coding: utf-8 -*-
"""04点巡检（2026-12-07）：人工定稿 04:00 整点抓取新增条目 NLLB 硬伤译文。

TechCrunch/The Verge 03:11「Apple could build an App Store for AI agents」：
机翻摘要出现「我们知道果」（Apple 被截断）、「博社」（Bloomberg 漏字）、
「App Store 部分」（section 误译）、「适合 AI 时代的模型」（model 误译为
AI 模型，实指商业模式）等硬伤。本脚本用人工定稿覆盖。

写入 JSON 覆盖表 + news.json，再经 scripts/regen_overrides.py 同步代码层。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TITLE_FIXES = {}

SUMMARY_FIXES = {
    "Apple could build an App Store for AI agents":
        "我们知道，苹果正加紧把 Siri 打造为完全具备智能体能力的 AI 聊天机器人，"
        "并致力于将其与第三方服务集成。此前有猜测认为，这些第三方扩展可能会在 App Store 中拥有独立板块。"
        "但彭博社的马克·格尔曼最新报道表明，苹果可能会更进一步——基本上将一款应用与其自有的 AI 智能体捆绑在一起，"
        "让 Siri 可以接入。这将使苹果在 AI 时代更新其商业模式，而不必完全放弃此前极其成功的 App Store 模式。"
        "不过格尔曼认为，这可能仍不足以帮助公司迎头赶上，他称之为一种「落后的软件思路」。",
}

TP = os.path.join(BASE, "data", "titles_override.json")
SP = os.path.join(BASE, "data", "summaries_override.json")
NP = os.path.join(BASE, "data", "news.json")


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    titles = load(TP)
    summaries = load(SP)
    news = load(NP)

    titles.update(TITLE_FIXES)
    summaries.update(SUMMARY_FIXES)

    n = 0
    for it in news["items"]:
        en = (it.get("title") or "").strip()
        if en in TITLE_FIXES:
            it["title_zh"] = TITLE_FIXES[en]
            it["translated"] = True
            n += 1
            print("[fix] title:", en, "=>", it["title_zh"])
        if en in SUMMARY_FIXES:
            it["summary_zh"] = SUMMARY_FIXES[en]
            it["translated"] = True
            n += 1
            print("[fix] summary:", en)

    save(TP, titles)
    save(SP, summaries)
    save(NP, news)
    print("[fix] 覆盖表标题 %d 条 / 摘要 %d 条；news.json 回填 %d 处"
          % (len(titles), len(summaries), n))


if __name__ == "__main__":
    main()
