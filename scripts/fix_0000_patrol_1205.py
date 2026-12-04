# -*- coding: utf-8 -*-
"""00:00 巡检：定稿本轮新增 3 条 NLLB 机翻硬伤。

00:00 整点抓取新增 3 条。机翻把 Multiverse Computing 译成「多元宇宙计算」、
Compact 译成「紧灰模型」、AWS 句译成「偷走了人工智能生成的游行」。
本脚本把人工定稿合并进 data/ 的 JSON 覆盖表并回填 news.json，随后由
scripts/regen_overrides.py 同步到代码层 manual_overrides.py（部署端 data/
是持久卷，只有代码层能随发布生效）。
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
SUFFIX = ".bak.0000patrol1205"

FIXES = [
    {
        "title": "Multiverse Computing Releases Compact Ash Models for 8 GB Edge Boards",
        "title_zh": "Multiverse Computing 发布面向 8 GB 边缘板的紧凑型 Ash 模型",
        "summary_zh": (
            "Multiverse Computing 于 2026 年 12 月 4 日发布 Ash 系列：Ash-Droid 与 Ash-Libero "
            "两款紧凑模型，均由 Physical Intelligence 的 π0.5 模型精简而来，参数量分别为 "
            "15.1 亿与 14.6 亿。在该公司的测试中，两者均可在配备 8 GB 内存的 NVIDIA Jetson "
            "Orin Nano Super 上运行。两款模型均为视觉-语言-动作模型，可将摄像头画面与"
            "书面指令转换为机器人动作。"
        ),
    },
    {
        "title": "AWS reinvents the cloud for its newest customers: AI agents",
        "title_zh": "AWS 为最新客户——AI 智能体——重塑云基础设施",
        "summary_zh": (
            "几年前，OpenAI、Anthropic 乃至 Google 等更直接的竞争对手在生成式 AI 领域抢得先机，"
            "Amazon 有时确实被认为落在了后面。如今它正努力扭转这一局面。"
        ),
    },
    {
        "title": "Bill Gates warns an unprecedented wave of AI cyberattacks will hit banks and hospitals before AI code secures them",
        "title_zh": "比尔·盖茨警告：在 AI 编写的代码筑牢防线之前，空前规模的 AI 网络攻击将先波及银行与医院",
        "summary_zh": (
            "盖茨表示，AI 生成的代码将在五到六年内取代人类编写的不安全代码，让网络安全恢复稳定。"
            "但在那之前，人类还得面对一个难题。"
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
        json.dump(data, f, ensure_ascii=False, indent=2)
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
        hits = [it for it in items if (it.get("title") or "").strip() == fix["title"]]
        if not hits:
            raise SystemExit("[fix] 未找到目标条目，终止: " + fix["title"])
        en = hits[0]["title"].strip()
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
