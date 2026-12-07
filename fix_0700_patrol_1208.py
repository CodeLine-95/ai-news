"""0700 巡检质量修复：对 07:00 轮新增 4 条做人工定稿并回填覆盖表。

根因：进程 07:00 重启后首轮抓取早于翻译引擎预热完成，4 条新资讯先以
NLLB 机翻入库；机翻在专有名词（DatologyAI / Teter / NeurIPS）与固定搭配
（block-generating / break ground）上误译明显，本脚本用人工定稿覆盖，
并同步写入 JSON 覆盖表，供 regen_overrides.py 固化到代码层。
"""
import json
import os

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVER = os.path.join(BASE, "data", "titles_override.json")
S_OVER = os.path.join(BASE, "data", "summaries_override.json")

FIXES = {
    "DatologyAI raises $100M at $1B valuation to help enterprises train their own AI models": (
        "DatologyAI 以 10 亿美元估值融资 1 亿美元，助力企业训练自有 AI 模型",
        "人工智能训练数据筛选初创公司 DatologyAI Inc. 于 2026 年 12 月 7 日宣布，以 10 亿美元估值完成 1 亿美元新融资。除在全球范围扩大客户部署外，这笔资金还将用于加速公司在前沿数据筛选领域的研究。",
    ),
    "House Transcript Shows Teter Was Willing to Stay Under Huang at NVIDIA": (
        "众议院访谈记录显示：Teter 愿在黄仁勋回归后留任 NVIDIA",
        "美国众议院外交事务委员会主席 Brian Mast 与「众议院中共问题特别委员会」主席 John Moolenaar 于 2026 年 12 月 7 日公布了 NVIDIA 总法律顾问 Tim Teter 在 2026 年 12 月 2 日宣誓访谈的完整记录。记录显示，NVIDIA 董事会曾询问 Teter：若 Jensen Huang（黄仁勋）恢复 CEO 职务，他是否会辞职？Teter 回答称，他希望帮助公司与同事，如果董事们希望他继续任职，他会留任。",
    ),
    "NVIDIA Demonstrates Block-Generating Sigma Models at NeurIPS": (
        "NVIDIA 在 NeurIPS 展示可生成区块的 Sigma 模型",
        "NVIDIA 于 2026 年 12 月 7 日发布其 NeurIPS 研究计划，包括 Nemotron-Labs-Sigma 的首次现场演示，以及涵盖物理 AI 与大气模拟的开放研究。共同目标是消除计算摩擦：智能体需等待每一步生成结果，机器人需要可靠的合成训练数据，而风暴尺度的大气模型反复运行成本高昂。",
    ),
    "NVIDIA Open Models Invite Researchers to Break Ground Across Fields": (
        "NVIDIA 开放模型邀请研究者在各领域开疆拓土",
        "研究者最有能力解决长期困扰各自领域的问题。在顶级机器学习会议之一 NeurIPS 上，NVIDIA 为研究者提供可自主掌控与改造的开放模型，帮助他们应对这些挑战。会议将持续至 12 月 12 日（周六），在悉尼举行，并在亚特兰大与巴黎设有卫星活动。NVIDIA 将举办活动展示面向智能体的新模型与工具：Nemotron-Labs-Sigma 的首次现场演示揭示了一种新型文本生成方法，为智能体解锁速度；NeMo User Sim 研讨会则介绍测试智能体的新方式。此外，NVIDIA 研究者凭借开放推理模型系列 Nemotron-Cascade 获得 NeurIPS 最佳论文奖。",
    ),
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    data = load_json(DATA)
    titles = load_json(T_OVER)
    summaries = load_json(S_OVER)
    patched = 0
    for it in data["items"]:
        en = (it.get("title") or "").strip()
        if en not in FIXES:
            continue
        zh_t, zh_s = FIXES[en]
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["translated"] = True
        it["method"] = "nllb+manual"
        titles[en] = zh_t
        summaries[en] = zh_s
        patched += 1
    dump_json(DATA, data)
    dump_json(T_OVER, titles)
    dump_json(S_OVER, summaries)
    print("写盘条目:", len(data["items"]), "人工定稿:", patched, flush=True)
    report.main()
    print("报告已重生成", flush=True)


if __name__ == "__main__":
    main()
