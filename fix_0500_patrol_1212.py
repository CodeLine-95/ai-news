# -*- coding: utf-8 -*-
"""2026-12-12 05:00 例行巡检：定稿本轮新增 4 条的 NLLB 机翻硬伤。

本轮新增条目 method=nllb，硬伤包括：SpaceX→「太空 X」、Colossus→「哥洛斯」、
Astra→「阿斯特拉」、Tom Brown→「姆·布朗」、Anthropic shares→「人类分享」、
guardrails→「护卫」、摘要截断等。按英文原文逐条定稿，写三层：
data/news.json + data/titles_override.json + data/summaries_override.json，
随后由 scripts/regen_overrides.py 固化到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

BY_ID = {
    "57545ea791bbe1b069839f108684d0ac": {
        "title": "SpaceX 在数据中心周围修建 64 英尺高墙，能阻止投诉吗？",
        "summary": "SpaceX 的 Colossus 数据中心一直遭到诉讼，被指构成噪音骚扰。也许一堵墙就能解决问题？",
    },
    "f3b8046567370d9fef5dc40b7e61ef41": {
        "title": "OpenAI 发布 GPT-6.3 Astra：支持直接音视频处理与长达一天的持续模式",
        "summary": "OpenAI 距上一代产品推出不到一个月便发布 GPT-6.3 Astra。它无需转录即可直接处理音频与视频，全新的持续模式还能让它自主工作超过一天。据 Artificial Analysis 评测，Astra 在单任务成本上占优，但整体表现仍小幅落后于 Anthropic 的 Claude Fable 5.2。（英文原文在此处截断）",
    },
    "11676eed239db306653013a5b0740b98": {
        "title": "汤姆·布朗承诺向近 2000 万儿童捐赠 Anthropic 股份",
        "summary": "Anthropic 联合创始人兼首席算力官汤姆·布朗与妻子米歇尔计划从个人持股中拿出 Anthropic 股份，捐赠给近 2000 万美国儿童。布朗于 2026 年 12 月 11 日宣布了这一消息。2022 年至 2026 年出生的每个孩子都将通过「特朗普账户」获得一份股份赠与；股份来自这对夫妇未来分配的个人持股，而非 Anthropic 新发行的股票。",
    },
    "3a4f3196b7cbda6e4c555dac607c06cb": {
        "title": "企业 AI 支出推动 FinOps 从云账单走向自动化护栏",
        "summary": "企业人工智能支出已悄然超出传统云账单模式的覆盖范围，使财务运营（FinOps）团队在模型供应商、网关与自主智能体等环节出现盲区。随着组织从孤立的 AI 试点转向生产部署，仅靠月度云厂商账单追踪支出，已无法反映全貌。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        iid = it.get("id", "")
        if iid in BY_ID:
            eng = it.get("title", "")
            fin = BY_ID[iid]
            it["title_zh"] = fin["title"]
            it["summary_zh"] = fin["summary"]
            it["translated"] = True
            it["method"] = "manual"
            titles[eng] = fin["title"]
            summaries[eng] = fin["summary"]
            hit += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表标题 %d / 摘要 %d 条"
          % (hit, len(titles), len(summaries)))


if __name__ == "__main__":
    main()
