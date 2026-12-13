# -*- coding: utf-8 -*-
"""2026-12-14 04:00 例行巡检：定稿休眠期补抓的 2 条资讯的 NLLB 机翻硬伤。

沙箱在 01:00 后休眠，02:00/03:00 两轮未执行；恢复后服务重启，
首轮抓取补抓到 2 条新资讯（03:15 The Decoder、03:33 TechCrunch），
逐条核对英文原文后定稿。
硬伤：Anthropic→「人类」、「Claude Code」→「Claude 代码」、
「未被迫提及」(unprompted) 语义生硬、语序不通。
定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Claude users\u2019 biggest request is AI safety": {
        "title": "Claude 用户最大的诉求是 AI 安全",
        "summary": (
            "Anthropic 向 490,074 名 Claude 和 Claude Code 用户发起调研，"
            "了解 AI 如何改变了他们的生活，以及他们希望这家公司提供什么。"
        ),
    },
    "People worry they'll forget how to think for themselves, Anthropic survey finds": {
        "title": "Anthropic 调查发现：人们担心自己会丧失独立思考能力",
        "summary": (
            "Anthropic 对 180 个国家的近 50 万名 Claude 用户展开调查。"
            "约 21.5 万人主动提及了对 AI 的依赖，其中 62% 表示，"
            "他们已经察觉到自己或他人对 AI 的依赖过重。"
            "对许多人而言，最大的担忧是失去独立思考的能力。"
        ),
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
            fix = FINAL[eng]
            it["title_zh"] = fix["title"]
            it["summary_zh"] = fix["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, fix in FINAL.items():
        titles[eng] = fix["title"]
        summaries[eng] = fix["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
