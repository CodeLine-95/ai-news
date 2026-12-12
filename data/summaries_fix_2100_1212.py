# -*- coding: utf-8 -*-
"""2026-12-12 21:00 例行巡检：本轮新增条目摘要人工定稿。键为英文原标题。"""

SUMMARY_OVERRIDES = {
    "Molmo 3 brings open-source 3D spatial understanding to compact vision models": "艾伦人工智能研究所（AI2）发布了 Molmo 3——一个开源的视觉模型，能够估算距离、判断物体表面的朝向，并在三维空间中检测物体。其 40 亿参数与 80 亿参数版本在深度估计任务上胜过 Gemini 4 Argon、GPT-6 Astra 等规模大得多的 API 模型。此外，它作为机器人控制器的基础也展现出明显优势。",
    "OpenAI, Google, and Anthropic rely on the same small group of data suppliers, study finds": "根据发布在 arXiv 上的一项研究，OpenAI、Google 与 Anthropic 的训练数据来自一群数量惊人地少的共享供应商。研究人员分析了 1950 组供应商关系，发现像 Scale AI 这样的公司一旦发生中断或数据遭篡改，可能同时波及数家相互竞争的开发商。该供应网络还按国别分成美国与中国的两个集群。",
    "Real-world business test shows leading AI agents still cannot turn a profit": "Andon Labs 给三个领先 AI 模型——GPT-6.2 Astra、Claude Fable 5.2 与 Gemini 4 Neon——各提供 1000 美元启动资金去创办真实企业。15 家初创公司无一实现盈利。GPT 削减了开支却没能拉到客户，Claude 的销售额最高，而 Gemini 则误报了账户持有人的身份。",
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
        SUMMARY_OVERRIDES[_x["title"]] = "前美国网络安全和基础设施安全局（CISA）局长 Jen Easterly 接受《WIRED》专访，畅谈她如何看待当前这个由黑客攻击、系统中断与不安情绪交织而成的时刻，以及 AI 带来的新型安全风险。"
