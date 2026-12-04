# -*- coding: utf-8 -*-
"""23:00 例行巡检：人工定稿 3 条 NLLB 机翻硬伤。

23:00 整点调度抓取 3 条新条目（NLLB 回填），均有明显机翻硬伤：
- MiniMax 股价条目：「股票升」「内日峰值」「收盘 17.19%高」「营业额达到 84.29 亿股的港元 14.23 亿美元」等语序与术语错乱；
- 韩国市场条目：Kakao 联盟被译成「可可联盟」，「一家旅行智能体」量词误用；
- 量子计算条目：「更早的测量」语义偏差，「时间成为正确性的一部分」表述生硬。

沿用定点定稿：基于英文原文重写标题与摘要，写入 news.json 与两覆盖表，
再同步代码层覆盖表，最后重建报告。全量 retranslate.py 会覆盖历史人工定稿，故不触发。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2300patrol1204"

FIX = {
    "South Korea’s Science Ministry Opens AI Agent Marketplace": {
        "title_zh": "韩国科学技术信息通信部开设 AI 智能体市场",
        "summary_zh": (
            "韩国科学技术信息通信部与国家信息社会研究院于 2026 年 12 月 4 日开设 AI 智能体市场，"
            "并同步推出与 Nol Universe 合作开发的旅行智能体。"
            "该平台由 Kakao 联盟构建，负责智能体及其配套工具的注册与分发。"
            "在政府 AI 智能体基础设施与生态项目框架下，"
            "此次上线把面向开发者的分发平台与面向消费者的应用结合在了一起。"
        ),
    },
    "MiniMax Shares Rally After M4 Release but Finish Below Intraday Peak": {
        "title_zh": "MiniMax 股价在 M4 发布后上涨，但收于日内高点下方",
        "summary_zh": (
            "港交所市场数据显示，2026 年 12 月 4 日 MiniMax 集团股价在香港收涨 17.19%，"
            "前一天该公司刚发布 M4 人工智能模型。"
            "该股收于 155.40 港元，较前收盘价 132.60 港元上涨 22.80 港元，"
            "但收盘仅保留了盘中部分涨幅。"
            "该股开盘报 152.40 港元，日内在 145.90 至 195.80 港元之间交易，"
            "最终低于日内高点。成交额达 142.3 亿港元，成交量 8429 万股；"
            "港交所数据显示公司市值约 547.7 亿港元。"
        ),
    },
    "Quantum Computing in 2027: AI Decoders Face the Real-Time Test": {
        "title_zh": "2027 年量子计算：AI 解码器迎来实时考验",
        "summary_zh": (
            "量子硬件持续产出测量结果，而解码器还在判断此前那些测量意味着什么。"
            "一个再聪明却迟到太久的答案，可能让系统落后。"
            "这在很现实的意义上，让时间成为正确性的一部分。"
        ),
    },
}


def backup(path):
    if os.path.exists(path):
        shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            it.pop("needs_retranslate", None)
            it.pop("retranslate_attempts", None)
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；两覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
