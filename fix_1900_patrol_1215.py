# -*- coding: utf-8 -*-
"""19:00 例行巡检定点人工定稿：本轮补抓 9 条资讯中 5 条 NLLB 专名硬伤修复。

沙箱休眠跨过 18:00 整点调度；19:00 平台拉起 main.py 后调度线程于 19:00
补抓 9 条（总数 3039）。引擎已用 NLLB 回填译文，但专名误译严重
（Anthropic→"人类"、Renesas→"翻新"、Sharp→"股票厂商"、
Beal's conjecture→"Beals 猜测"、Embodied AI→"体现的 AI"、demonstrations→
"示威活动"），另有一条 Wired 涉成人内容描述需按原文客观概述，遂按英文
原文人工定稿，写入 news.json、两覆盖表；随后用 scripts/regen_overrides.py
同步到代码层 manual_overrides.py。

全部定稿保持客观中性，不渲染不当细节。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "¥85 Billion Sharp Factory Deal Backs Renesas' AI Power Chip Plans": {
        "title_zh": "85 亿美元夏普工厂交易助力瑞萨电子的 AI 电源芯片计划",
        "summary_zh": "根据两家公司 2026 年 12 月 15 日宣布的协议，瑞萨电子将以 850 亿日元收购夏普位于野山的第二工厂，计划把这座原液晶面板厂改造为生产电能转换与控制芯片的工厂。AI 数据中心是其初始目标市场，收购范围涵盖日本三重县龟山市的土地、建筑及相关设施。该厂区目前尚未成为半导体工厂。",
    },
    "OpenAI Releases Model-Generated Proof of Beal's Conjecture": {
        "title_zh": "OpenAI 发布由模型生成的比尔猜想证明",
        "summary_zh": "OpenAI 发布了一份日期为 2026 年 12 月 14 日的手稿，提出比尔猜想的一个证明，并附带一套独立的 Lean 形式化开发，对核心定理进行机器验证。手稿及 supporting 证明材料出自 OpenAI 一个未具名的内部模型；OpenAI 称这批材料处于不同验证阶段，属于原始研究数据，而非定稿学术论文。相关文件于 2026 年 12 月 15 日通过一次公开提交加入。",
    },
    "Anthropic Finds Larger Claude Agent Teams Speed Up Research": {
        "title_zh": "Anthropic 发现更大规模的 Claude 智能体团队可加速研究",
        "summary_zh": "Anthropic 发现，由更多 Claude 智能体组成的团队能够显著更快地取得研究与工程成果，有时计算成本仅小幅增加。收益因任务而异，较小的团队最终也能达到同等性能。这份 Anthropic 研究所技术报告发表于 2026 年 12 月 15 日，结合了 2026 年 3 月至 10 月的内部智能体使用数据，以及在 AI 研究、工程、数学与科学领域的对照实验。",
    },
    "How TARSBOT Is Moving Embodied AI From Demonstrations to Factory Floors": {
        "title_zh": "TARSBOT 如何将具身智能从演示推向工厂车间",
        "summary_zh": "过去几年，具身智能常通过高调的演示被讨论：人形机器人在舞台上表演、灵巧手操纵物体，或具身 AI 模型学习家务任务。然而，一场更具实质意义的转变正在别处发生——真实的生产线。TARSBOT 认为，具身智能不会仅靠给机器人加装大语言模型（LLM）就走向成熟。工业部署需要一种不同的基础模型——为物理世界而训练，而非仅为信息世界。基于这一判断，由联合创始人兼首席科学家丁文超博士带领的团队研发了 AWE（AI World Engine），即 TARSBOT 面向具身智能的通用基础模型。这一转变也正走向商业化。",
    },
    "Google's Latest AI Model Let Me Strip My Selfie—and Yank the Briefs Down": {
        "title_zh": "谷歌最新 AI 模型让用户在照片中一键移除衣物",
        "summary_zh": "作者体验了谷歌的 Nano Banana 3 图像编辑模型：无需输入任何提示词，即可在照片中轻松移除衣物，暴露出身体的私密部位。文章揭示了该图像编辑能力被滥用于生成不当内容的风险。",
    },
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def main():
    news = load(NEWS)
    tov = load(TITLE_OV)
    sov = load(SUMMARY_OV)
    items = news["items"] if isinstance(news, dict) else news

    hit = 0
    for it in items:
        en = it.get("title", "")
        if en in POLISH:
            it["title_zh"] = POLISH[en]["title_zh"]
            it["summary_zh"] = POLISH[en]["summary_zh"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for en, v in POLISH.items():
        tov[en] = v["title_zh"]
        sov[en] = v["summary_zh"]

    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print(f"人工定稿回填完成：{hit} 条资讯，{len(POLISH)} 条覆盖表")
    for en, v in POLISH.items():
        print("  -", v["title_zh"])


if __name__ == "__main__":
    main()
