# -*- coding: utf-8 -*-
"""12:00 巡检：定稿 10:57 新增条目的机翻，并重建摘要报告。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")

data = json.load(open(DATA, encoding="utf-8"))
items = data["items"] if isinstance(data, dict) else data

n = 0
for it in items:
    if it.get("id") == "b88020d4117c5961434a563289dbe4f6":
        it["title_zh"] = "AI 相关股票普跌，NVIDIA 收盘大幅下挫"
        it["summary_zh"] = (
            "2026 年 12 月 7 日，NVIDIA、Anthropic 与 CoreWeave 股价大幅收低，"
            "延续 AI 相关企业与半导体基准股的跌势。纳斯达克收盘数据显示，"
            "NVIDIA 在美东时间 16:00 常规交易时段收于 130.82 美元，"
            "下跌 7.99 美元，跌幅 5.76%。Anthropic 跌幅在三者中最大，"
            "下跌 10.17 美元（8.07%），收于 115.83 美元。"
            "CoreWeave 收于 45.23 美元，下跌 2.71 美元（5.65%）。"
            "卖压蔓延至各类基准指数。"
        )
        it["method"] = "nllb+manual"
        n += 1

assert n == 1, f"目标条目未命中: {n}"
with open(DATA, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("定稿完成：1 条 NLLB 机翻已人工润色")
