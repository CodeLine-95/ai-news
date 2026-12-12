# -*- coding: utf-8 -*-
"""2026-12-12 21:00 例行巡检：本轮新增条目标题人工定稿。键为英文原标题。"""

TITLE_OVERRIDES = {
    "Molmo 3 brings open-source 3D spatial understanding to compact vision models": "Molmo 3 将开源 3D 空间理解能力带入紧凑型视觉模型",
    "OpenAI, Google, and Anthropic rely on the same small group of data suppliers, study finds": "研究发现：OpenAI、Google 与 Anthropic 依赖同一小群数据供应商",
    "Real-world business test shows leading AI agents still cannot turn a profit": "真实商业测试显示：领先 AI 智能体仍无法盈利",
}

# Wired 21:00 新增条目：以数据中的原始英文标题为 key（含弯引号，避免字符不匹配）
import json as _json
import os as _os
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(__file__)), "data", "news.json")
with open(_DATA, "r", encoding="utf-8") as _f:
    _items = _json.load(_f)
if isinstance(_items, dict):
    _items = _items.get("items", [])
for _x in _items:
    if _x.get("id", "").startswith("04b63b366b9b"):
        TITLE_OVERRIDES[_x["title"]] = "AI 安全风险造就了一个正在收拢的「危险窗口」"
