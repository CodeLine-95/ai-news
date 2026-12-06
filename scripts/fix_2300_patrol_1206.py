# -*- coding: utf-8 -*-
"""23:00 例行巡检质量修复：人工定稿 4 条 NLLB 机翻硬伤。

硬伤类型：
  1) Unite.AI 能源预测稿：dispatch 误译为「发射」、degradation 误译为「降级」，
     battery asset 的生命周期价值语义被译反；
  2) The Decoder 柏拉图稿：eight families 误译为「八个家庭」（应为模型家族/系列），
     lookup keys 误译为「搜索密钥」；
  3) The Decoder Pangram 稿：专名 Pangram 误译为「潘格拉姆公司」，
     "65 percent of the time" 误译为「65%的时间」；
  4) The Decoder 投票指导稿：「大约10%的美国在Claude.ai上的谈话」定语错乱。

写入 JSON 覆盖表 + 直接回填 news.json，随后用 regen_overrides.py 同步代码层。
"""
import json
import os
import shutil
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = {
    "AI and Energy in 2027: Forecasting and Battery Control Will Converge": (
        "2027 年人工智能与能源：预测和电池控制将走向融合",
        "电池可以在今天下午赚取更多收益，却在整个生命周期中沦为更差的资产。可再生电力预测的平均水平可能提高，却错过对运营商最关键的那些小时。电力决策让这些矛盾变得具体：模型的评分与系统的实际价值可能朝不同方向变化。到 2027 年，真正有用的进步将是把预测与调度、电池衰减以及电网的物理限制联系起来。",
        "80b953fba94e8a93ed954dc7a0f80ed0",
    ),
    "AI models may be building Plato's vision of one shared factual world": (
        "AI 模型可能正在构建柏拉图设想的「共享事实世界」",
        "斯坦福研究人员在 8 个系列的 12 个语言模型之间传输了内部信号，且无需重新训练。一个简单的数学变换让一个模型可以使用另一个模型的查找键，甚至重新获取它已存储的事实。这些发现支持一种假设：所有受测模型共享一个紧凑而通用的知识空间。",
        "4c02128901393d7581453759fd6b87d0",
    ),
    "Pangram's own CEO says people trust the AI detector more than they should": (
        "Pangram 自家 CEO 说，人们对 AI 检测器的信任超出了它应有的水平",
        "就连 Pangram 的首席执行官 Max Spero 也说，检测器并非完全准确。它最薄弱的环节是人机混合写作——在公司自己的测试中，对这类文本的判断正确率只有 65%。这是个问题，因为混合写作很可能正是大多数人使用 AI 的方式。",
        "5f21f99e89dcbf1f3abf6a586fb34672",
    ),
    "Less news coverage pushed Claude users to seek more voting guidance": (
        "新闻曝光减少，促使 Claude 用户更多寻求投票指导",
        "在美国大选日，Claude.ai 上约 10% 的美国用户对话涉及政治，这是 Anthropic 在美国大选期间观察到的最高比例。关于某场竞选或投票措施的新闻报道越少，人们就越常向 Claude 求助，询问该如何投票。",
        "cffd5f69816efa6410a8a4b4994f7875",
    ),
}


def main():
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    idx = {it.get("id"): it for it in data.get("items", [])}
    changed = 0
    for en, (zh_t, zh_s, tid) in FIXES.items():
        titles[en] = zh_t
        summaries[en] = zh_s
        it = idx.get(tid)
        if it and (it.get("title") or "").strip() == en:
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            changed += 1
        else:
            print("[fix2300] 警告：id %s 未匹配或标题不一致：%s" % (tid, en[:50]))

    tag = datetime.now().strftime("%H%M")
    shutil.copy(DATA, DATA + ".bak." + tag + "patrol1206")
    for path, obj in ((T_JSON, titles), (S_JSON, summaries), (DATA, data)):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    print("[fix2300] 定稿 %d 条回填 news.json，覆盖表标题 %d / 摘要 %d"
          % (changed, len(titles), len(summaries)))
    return 0 if changed == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
