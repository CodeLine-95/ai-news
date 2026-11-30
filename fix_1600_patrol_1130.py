# -*- coding: utf-8 -*-
"""16:00 例行巡检：定稿 4 条 NLLB 硬伤（16:00 新增批次）。

回写三处，确保部署端持久卷与代码层覆盖表一致、不被重译流程回退：
  1) data/news.json
  2) data/titles_override.json / data/summaries_override.json
  3) manual_overrides.py（代码层）
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

FIX = {
    "Auchan Retail Tests AI Shelf Monitoring at Bordeaux Hypermarket": (
        "欧尚零售在波尔多大型超市测试 AI 货架监测",
        "欧尚零售（Auchan Retail）于 2026 年 11 月 30 日宣布，正与埃森哲（Accenture）和 Vusion "
        "在其波尔多-布利亚克（Bordeaux-Bouliac）大型超市测试一套 AI 支持的门店运营系统。"
        "该系统部署了 7.5 万多个电子货架标签，旨在把货架信号转化为员工可优先处理的任务。"
        "该门店于 2026 年 11 月 24 日开业，作为欧尚下一代大型超市模式的实景测试场地。",
    ),
    "Ericsson Finds GenAI Traffic Small but More Uplink-Intensive": (
        "爱立信发现 GenAI 流量占比虽小，但上行链路更密集",
        "爱立信于 2026 年 11 月 30 日发布《2026 年 11 月移动性报告》，发现在一个移动市场较为先进的地区，"
        "消费者生成式 AI（GenAI）流量在 18 个月内增长了五倍，占移动数据流量的比例从约 0.06% 升至 0.31%，"
        "但相较一般移动流量仍更偏向上行链路。该结果来自单一运营商的网络，其中高端智能手机占主导，"
        "并非全球性估计。",
    ),
    "‘Like Being Friends With Your Drug Dealer’: Inside AA for AI": (
        "「就像和你的毒贩做朋友」：走进 AI 版匿名戒酒会",
        "专家称，新一波 AI 成瘾者正转向十二步互助计划，试图戒除对 Claude 和 ChatGPT 的依赖。"
        "但在一个越来越围绕这项技术构建的世界里，如何保持「清醒」？",
    ),
    "Astrobase Raises $75M Series A to Advance Reusable Rocket Development": (
        "Astrobase 完成 7500 万美元 A 轮融资，推进可重复使用火箭研发",
        "Peak XV Partners 于 2026 年 11 月 30 日宣布领投对 Astrobase Space Technologies 的 "
        "7500 万美元（7 亿卢比）A 轮投资。Astrobase 表示，资金将用于 EVEREST 热试车与可靠性工作、"
        "首枚飞行载具，以及其工厂和测试设施。Astrobase 于 2024 年开始研发大型可重复使用火箭，"
        "并设定了从印度本土实现每年 1000 吨发射能力的长期目标。",
    ),
}


def update_code_overrides():
    """在 manual_overrides.py 的两个字典末尾插入新条目（幂等）。"""
    p = os.path.join(BASE, "manual_overrides.py")
    src = open(p, encoding="utf-8").read()
    inserted = 0
    for dict_name, idx in (("TITLE_OVERRIDES", 0), ("SUMMARY_OVERRIDES", 1)):
        start = src.find(dict_name + " = {")
        if start < 0:
            print("[warn] 未找到", dict_name)
            continue
        end = src.find("\n}", start)
        if end < 0:
            print("[warn] 未找到", dict_name, "闭合")
            continue
        for en, pair in FIX.items():
            zh = pair[idx]
            if en in src[start:end]:
                continue
            line = "\n    %r: %r," % (en, zh)
            src = src[:end] + line + src[end:]
            inserted += 1
            end += len(line)
    if inserted:
        open(p, "w", encoding="utf-8").write(src)
    print("[fix] 代码层覆盖表新增 %d 条" % inserted)


def main():
    fp = os.path.join(DATA, "news.json")
    with open(fp, encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"] if isinstance(db, dict) else db

    tov = json.load(open(os.path.join(DATA, "titles_override.json"), encoding="utf-8"))
    sov = json.load(open(os.path.join(DATA, "summaries_override.json"), encoding="utf-8"))

    changed = 0
    matched = set()
    for it in items:
        en = it.get("title", "")
        if en in FIX:
            matched.add(en)
            title_zh, summary_zh = FIX[en]
            for key, value in (("title_zh", title_zh), ("summary_zh", summary_zh)):
                if it.get(key) != value:
                    it[key] = value
                    it["translated"] = True
                    it["method"] = "nllb+manual"
                    changed += 1
                    print("[fix] %s: %s" % (key, en[:58]))
            tov[en] = title_zh
            sov[en] = summary_zh

    missing = set(FIX) - matched
    if missing:
        print("[warn] 未匹配到条目:", missing)

    json.dump(tov, open(os.path.join(DATA, "titles_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(sov, open(os.path.join(DATA, "summaries_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(db, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    update_code_overrides()
    print("[fix] 变更 %d 处 | 覆盖表 标题 %d 条 / 摘要 %d 条"
          % (changed, len(tov), len(sov)))


if __name__ == "__main__":
    main()
