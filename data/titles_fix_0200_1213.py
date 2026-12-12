# -*- coding: utf-8 -*-
"""2026-12-13 02:00 例行巡检：本轮新增条目标题人工定稿。键为英文原标题。"""

TITLE_OVERRIDES = {}

# 以数据中原始英文标题为 key（含弯引号，避免字符不匹配）
import json as _json
import os as _os
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(__file__)), "data", "news.json")
with open(_DATA, "r", encoding="utf-8") as _f:
    _items = _json.load(_f)
if isinstance(_items, dict):
    _items = _items.get("items", [])
_FIX = {
    "2b52324bc70ff2": "据报道，OpenAI 营收大幅放缓",
    "12e1c9afd6cf6d": "OpenAI 新公布的用水与用电数据未见全貌",
    "30bdca2992a4b8": "英国 AI 安全监管机构发布首份前沿模型行动指南",
    "63ba25e1d0dde6": "OpenAI 与 Anthropic 前安全内部人士转向立法者，要求约束前雇主",
}
for _x in _items:
    for _pfx, _zh in _FIX.items():
        if _x.get("id", "").startswith(_pfx):
            TITLE_OVERRIDES[_x["title"]] = _zh
