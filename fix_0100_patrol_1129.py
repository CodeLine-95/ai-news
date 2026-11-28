# -*- coding: utf-8 -*-
"""01 点巡检：定稿 2 条 NLLB 机翻硬伤并写回覆盖表。

本轮（2026-11-29 01:00）整点自动抓取新增 2 条，机翻存在明显缺陷：
  1) 'Google Enhances its Open-Source MaxText Training Framework for Long-Context Training'
     training 误译为「培训」（应为「训练」）；「computational, memory, and
     communication bottlenecks」被译成「计算，记忆和沟通瓶」，语义崩坏；
     context-parallelism 误译为「文本平行化」。
  2) 'Slack vs. Miro: Team Communication or Visual Collaboration?'
     Slack / Miro 品牌名被音译为「斯拉克 / 米罗」；「a channel is a running
     exchange, while a canvas gives ideas a spatial relationship」被译成
     「一个道是运行交流，而一个布给了想法空间关系」，语义崩坏；
     Quick Verdict / Choose 等小标题未作自然中文处理。

人工定稿后写回 data 与 JSON 覆盖表，随后运行 scripts/regen_overrides.py 同步到代码层。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = [
    (
        "Google Enhances its Open-Source MaxText Training Framework for Long-Context Training",
        "Google 增强其开源 MaxText 训练框架，支持长上下文训练",
        "为解决长上下文训练在计算、内存和通信方面的瓶颈，Google 在其开源 JAX 训练框架 MaxText 中"
        "集成了四种上下文并行（context-parallelism）策略，使大语言模型能够在 Cloud TPU 上进行"
        "上下文长度最高达 1400 万 token 的训练。",
    ),
    (
        "Slack vs. Miro: Team Communication or Visual Collaboration?",
        "Slack 对比 Miro：团队沟通还是可视化协作？",
        "有些团队问题需要对话来解决，另一些则需要所有人同时看到同一条客户旅程、流程或相互竞争的想法。"
        "Slack 与 Miro 都支持协作，但协作的形态很关键：频道（channel）是持续进行的信息交流，而画布"
        "（canvas）则为想法赋予空间上的关联。快速结论：日常沟通、快速协调以及把同事与其使用的工具"
        "连接起来，选 Slack；研讨会、流程梳理和可视化问题解决，选 Miro。",
    ),
]


def main():
    for en, zh_title, zh_summary in FIXES:
        for path, val in ((T_JSON, zh_title), (S_JSON, zh_summary)):
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
            if d.get(en) != val:
                d[en] = val
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(d, f, ensure_ascii=False, indent=2)
                print("[fix_0100] 已更新覆盖表:", os.path.basename(path), "|", en[:50])

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        for en, zh_title, zh_summary in FIXES:
            if it.get("title") == en:
                it["title_zh"] = zh_title
                it["summary_zh"] = zh_summary
                it["translated"] = True
                it["method"] = "nllb+manual"
                hit += 1
                print("[fix_0100] 已回写:", en[:60])
    if hit:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("[fix_0100] 已回写 news.json，命中条目:", hit)
    else:
        print("[fix_0100] 未命中条目，未改动数据")


if __name__ == "__main__":
    main()
