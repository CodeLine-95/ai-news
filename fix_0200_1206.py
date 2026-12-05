# -*- coding: utf-8 -*-
"""02点巡检：人工定稿 2026-12-06 新增 2 条 NLLB 硬伤译文。

1) Anthropic 被译为「人类」/ Move Up 译为「向后移动」/ Post-Quantum 译为「量子后」
2) AWS 摘要首句语法不通（「计算元素适应性」）
定稿写入 JSON 覆盖表 + news.json，再经 scripts/regen_overrides.py 同步代码层。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

TITLE_FIXES = {
    "Anthropic and OpenAI Move Up Post-Quantum Migration After AI Discoveries":
        "AI 发现弱点后，Anthropic 与 OpenAI 提前后量子加密迁移",
}

SUMMARY_FIXES = {
    "AWS and the economics of expertise":
        "人工智能智能体是一类全新的计算元素——与确定性运行的传统应用不同，它们具备适应性。"
        "它们已经在独立任务中创造价值。但要将它们部署到构成企业管理活动的复杂、跨职能工作中，"
        "仍需要目前尚不存在的共享基础设施。",
    "Anthropic and OpenAI Move Up Post-Quantum Migration After AI Discoveries":
        "Anthropic 与 OpenAI 在 2026 年 12 月 5 日的联合声明中表示，研究人员在分别测试未发布模型时，"
        "发现了保护互联网的部分加密技术中的弱点。两家公司都将各自系统向后量子加密的迁移计划"
        "从数年之后提前到 2027 年上半年，其中关键系统将更早完成。",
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
