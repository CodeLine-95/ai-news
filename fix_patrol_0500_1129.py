# -*- coding: utf-8 -*-
"""2026-11-29 05:00 例行巡检：定稿 04:45 整点新增的 1 条 NLLB 硬伤。

本轮错译：
- 标题开头 Anthropic 被译成「人类杂志」（公司名彻底丢失）
- 摘要开头 Anthropic 被译成「人类」，读成「人类一直在试图解决...」
同引擎重译会复现同类错误，沿用人工定稿覆盖表（优先级最高）。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")

FIXES = {
    "Anthropic denies that Claude is ‘trained to sabotage work’": (
        "Anthropic 否认 Claude 被「训练去破坏工作」",
        "Anthropic 一直在回应外界对其聊天机器人 Claude 破坏某些类型工作的指控。",
    ),
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    titles, summaries = load(T_JSON), load(S_JSON)
    for key, (title_zh, summary_zh) in FIXES.items():
        titles[key] = title_zh
        summaries[key] = summary_zh
    save(T_JSON, titles)
    save(S_JSON, summaries)

    news = load(NEWS)
    fixed = 0
    for it in news["items"]:
        fix = FIXES.get(it.get("title"))
        if not fix:
            continue
        it["title_zh"], it["summary_zh"] = fix
        it["translated"] = True
        it["method"] = "manual"
        fixed += 1
    save(NEWS, news)

    import report
    report.main()
    print("定稿条目数:", fixed)


if __name__ == "__main__":
    main()
