# -*- coding: utf-8 -*-
"""03点巡检（2026-12-06）：人工定稿 03:00 整点抓取新增 2 条 NLLB 硬伤译文。

1) Simon Willison 02:13：post-quantum 被译为「量子后」，网格/格密码表述不准
2) TechCrunch 02:51：摘要「完全现人工智能生成的音乐」语法错乱、语义相反
   （原文 stopped short of removing or fully demonetizing = 未删除也未完全取消变现）

定稿写入 JSON 覆盖表 + news.json，再经 scripts/regen_overrides.py 同步代码层。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TITLE_FIXES = {
    "Quoting Joint statement from OpenAI and Anthropic":
        "引述 OpenAI 与 Anthropic 的联合声明",
    "YouTube says it’s cutting off ‘fully AI’ tracks from subscription payouts":
        "YouTube 称将停止向「完全由 AI 生成」的曲目支付订阅分成",
}

SUMMARY_FIXES = {
    "Quoting Joint statement from OpenAI and Anthropic":
        "近几个月，OpenAI 与 Anthropic 的研究人员在测试未发布模型时，分别发现保护互联网的部分加密技术存在弱点。"
        "这些弱点源于底层数学，且一直存在。相关发现不影响 NIST 的后量子标准，也不会对公众构成直接威胁。"
        "［……］我们强烈支持政府加快转向后量子密码学的呼吁——新标准基于不同的数学原理，不存在相同弱点。"
        "这些弱点也与 Anthropic 近期关于格密码的论文无关。",
    "YouTube says it’s cutting off ‘fully AI’ tracks from subscription payouts":
        "YouTube 表示并未删除 AI 生成的音乐，也没有对其完全取消变现。",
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
