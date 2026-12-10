# -*- coding: utf-8 -*-
"""2026-12-10 11:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

主要问题：专名误译（Magic→魔术、Nothing→没有什么、Nscale→NScale）、
标题未译（Ramps Down 整句保留英文）、术语误译（AI Alignment→人工智能调整、
Runtime→运行时间、challenger→更具挑战性）以及语义反向（缩减建设→开始建设）。
逐条定稿后写覆盖表并回写 news.json、重生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Magic Shifts From Frontier Models to AI Alignment Research": {
        "title": "Magic 从前沿模型转向 AI 对齐研究",
        "summary": "Magic 正结束对前沿 AI 模型的追逐，转而投入名为 Longrun 的新计划，聚焦 AI 对齐研究，而不是接受估值 100 亿美元的风险投资报价。联合创始人 Eric Steinberger 在 2026 年 12 月 9 日的公告中表示，接受这笔资金会让 Magic 被此前的发展路径束缚。公司计划通过将为大规模 GPU 工作负载打造的基础设施工具商业化，为新方向提供资金。",
    },
    "Nothing plans to be more than a challenger in AI wearables, says Carl Pei": {
        "title": "Carl Pei：Nothing 不甘只做 AI 可穿戴领域的挑战者",
        "summary": "Carl Pei 表示，Nothing 在流程上还不是一家 AI 原生公司，他希望公司加快转型步伐。",
    },
    "Nscale Ramps Down Monarch AI Campus Construction as Financing Lags": {
        "title": "融资进展滞后，Nscale 缩减 Monarch AI 园区建设规模",
        "summary": "据路透社 2026 年 12 月 9 日报道，Nscale 正开始逐步缩减其位于西弗吉尼亚州 Monarch Compute Campus 的建设，同时仍在争取项目全额融资。工程预计分阶段暂停，而非立即全面停工。Nscale 表示，当前市场状况导致融资流程耗时更久；公司预计在 2027 年第一季度完成融资，随后恢复建设。",
    },
    "Inside Production AI Agents: State, Control Loops, and Runtime Architecture": {
        "title": "深入生产环境 AI 智能体：状态、控制循环与运行时架构",
        "summary": "从简单的浏览器扩展到企业工作流，AI 智能体无处不在，正在改变我们与语言模型交互的方式。但 AI 智能体不只是带工具的大型语言模型（LLM）。它是一种架构层面的运行时，专门用于在持有持久状态、并能动态决策下一步行动的情况下，执行自主执行循环以达成目标。",
    },
}


def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_1100_1210] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    for it in data["items"]:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
            it["method"] = "manual"
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1100_1210] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
