# -*- coding: utf-8 -*-
"""2026-12-13 03:00 例行巡检：本轮新增条目摘要人工定稿。键为英文原标题。"""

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
    "5cbb356a547c796d": "OpenAI 解释了 Codex「持久模式」的设计初衷：让 GPT-6.3 Astra 无需重复提示即可处理多步骤项目。从应用迁移到 3D 场景，Codex 会自行不断打磨工作，在「休息（Resting）」状态下不消耗任何 token。代价是：用户在部分任务上可能更快触及用量上限。",
}
for _x in _items:
    for _pfx, _zh in _FIX.items():
        if _x.get("id", "").startswith(_pfx):
            SUMMARY_OVERRIDES[_x["title"]] = _zh
