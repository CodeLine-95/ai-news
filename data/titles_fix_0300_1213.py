# -*- coding: utf-8 -*-
"""2026-12-13 03:00 例行巡检：本轮新增条目标题人工定稿。键为英文原标题。"""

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
    "5cbb356a547c796d": "OpenAI 详解 Codex「持久模式」：让 GPT-6.3 Astra 无需重复提示即可持续工作",
}
for _x in _items:
    for _pfx, _zh in _FIX.items():
        if _x.get("id", "").startswith(_pfx):
            TITLE_OVERRIDES[_x["title"]] = _zh
