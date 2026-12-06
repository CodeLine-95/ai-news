# -*- coding: utf-8 -*-
"""0200 巡检：人工定稿 2026-12-07 新增 2 条 NLLB 机翻硬伤。

1) Reynolds / UK frontier AI：标题「缓慢边境」「反生产的」等地道译法
2) Hinton / Silicon Valley predictions：「病毒性预测」「面值」等地道译法

定稿写入 JSON 覆盖表 + news.json，再经 scripts/regen_overrides.py 同步代码层。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

TITLE_FIXES = {
    "Reynolds Says UK Law to Slow Frontier AI Would Be Counterproductive":
        "雷诺兹称，英国出台放缓前沿 AI 发展的法律将适得其反",
}

SUMMARY_FIXES = {
    "Reynolds Says UK Law to Slow Frontier AI Would Be Counterproductive":
        "英国商务大臣乔纳森·雷诺兹在 2026 年 12 月 6 日接受 BBC 采访时表示，"
        "他反对通过国家立法来放缓前沿人工智能的发展，认为任何让英国无法获得最新模型的"
        "举措都会适得其反。他的回答将「持续获得开发者支持」视为英国实施有效监管的前提，"
        "与此同时，其他高级官员正呼吁加强安全措施与独立测试。",
    "Why you shouldn't blindly trust AI predictions from Silicon Valley":
        "杰弗里·辛顿那句广为流传的 2016 年预言——人工智能将取代放射科医生——"
        "依据的是他一名前博士生的经历：这位学生大部分时间都在看影像，却几乎不与患者交流。"
        "他那句随口说出的判断传遍了全世界。这恰好说明，为什么不该把硅谷人工智能圈里的"
        "每一个预测都照单全收。",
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
