# -*- coding: utf-8 -*-
"""2026-12-13 02:00 例行巡检：本轮新增条目摘要人工定稿。键为英文原标题。"""

SUMMARY_OVERRIDES = {}

# 以数据中原始英文标题为 key（含弯引号，避免字符不匹配）
import json as _json
import os as _os
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(__file__)), "data", "news.json")
with open(_DATA, "r", encoding="utf-8") as _f:
    _items = _json.load(_f)
if isinstance(_items, dict):
    _items = _items.get("items", [])
_FIX = {
    "2b52324bc70ff2": "据报道，OpenAI 在 11 月未达成大部分营收目标。",
    "12e1c9afd6cf6d": "OpenAI 用芝麻粒和看电视秒数来衡量环境影响，而非数据中心真正给社区带来的负担。本周发布的一份新技术报告和博客文章披露，单次 ChatGPT 查询的中位能耗为 0.33 瓦时（约合 15 秒电视），用水 0.002 毫升，仅芝麻粒大小的一滴。但披露中藏着一个关键警告：OpenAI 衡量的是单次查询，而非运行这些查询的庞大数据中心，更不用说生活在数据中心阴影下的社区所受的影响。「它衡量的是查询，而不是社区。」",
    "30bdca2992a4b8": "英国人工智能安全研究所（AI Security Institute）发布了首批三份技术指南，概述前沿 AI 开发者应如何监控其系统、报告研究进展并记录风险。Anthropic、Google DeepMind 与 OpenAI 对早期草案提供了反馈，但该研究所表示，仅遵循这些指南并不足以认定某家开发商是安全的。",
    "63ba25e1d0dde6": "前 OpenAI 与 Anthropic 的安全员工正推动立法，以放缓前沿 AI 的发展。他们指出，实验室内部的竞争压力已削弱了确保 AI 安全的努力。",
}
for _x in _items:
    for _pfx, _zh in _FIX.items():
        if _x.get("id", "").startswith(_pfx):
            SUMMARY_OVERRIDES[_x["title"]] = _zh
