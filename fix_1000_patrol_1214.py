# -*- coding: utf-8 -*-
"""10:00 例行巡检定点人工定稿：本轮新增 3 条 Unite.AI 资讯 NLLB 直译硬伤修复。

- Microsoft Azure 存储恢复：「Manual Work Outstanding」误译为「手册工作杰出」
- Faraday Future：标题缺主语、摘要末句截断
- LG 电子 UL 认证：摘要句式不通顺

写入三层：data/news.json + data/{titles,summaries}_override.json，
随后由 scripts/regen_overrides.py 同步到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Microsoft Reports Azure Storage Recovery with Manual Work Outstanding": {
        "title_zh": "微软报告 Azure 存储恢复进展，部分存储集群仍需人工处置",
        "summary_zh": "微软报告称，截至 2026 年 12 月 14 日 UTC 时间 01:31，Azure 存储故障影响的虚拟机中约 80% 已恢复，但部分存储集群仍需进一步排查与手动恢复。此次中断波及多个地区，可能影响到依赖受损存储的 Azure 服务，因此不同产品和地区的恢复进度存在差异。",
    },
    "LG Electronics Earns UL Safety Certification for Industrial Robot AI": {
        "title_zh": "LG 电子工业机器人 AI 获得 UL 安全认证",
        "summary_zh": "LG 电子于 2026 年 12 月 14 日宣布，其制造流程机器人所采用的视觉-语言-动作（VLA）技术，以及开发与该技术相关的流程，已获得 UL Solutions 的 AI 安全认证。该评估为 LG 的工业物理 AI 走向商业化提供了独立的安全审查，但并不意味着 UL 认证了 LG 的每一款机器人，也不构成产品发布。",
    },
    "Faraday Future Plans Auto Business Sale to Focus on Physical AI": {
        "title_zh": "法拉第未来拟出售汽车业务，聚焦物理 AI",
        "summary_zh": "法拉第未来正为其汽车业务及相关资产寻找买家，计划退出整车制造，转而专注于机器人价值链、VisiCabin 应用及物理 AI 投资持股中的 AI 技术。这份经董事会批准、于 2026 年 12 月 13 日公布的方案启动了一轮全球竞争性出售流程，但交易尚未完成，能否缓解财务压力仍取决于能否吸引到买家并达成可接受的条件。",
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
