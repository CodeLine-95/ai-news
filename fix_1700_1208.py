# -*- coding: utf-8 -*-
"""2026-12-08 17:00 例行巡检：人工定稿本轮新增 3 条机翻硬伤译文。

17:00 整点抓取新增 3 条（总计 3103），NLLB-200 机翻硬伤：

1) 'SeeTrue Wins Dutch Approval for AI Screening on Smiths Detection Scanner'
   （Unite.AI, 16:25）
   - 品牌名 Smiths Detection 被硬译成「史密斯检测扫描仪」；
   - 「选运营商」等表述生硬，漏译 checkpoint CT scanner 准确含义。

2) 'Suno wants to label AI music by human effort but won't explain how it measures creativity'
   （The Decoder, 16:52）
   - 品牌名 Suno 被音译成「苏诺」；
   - label by human effort 误译为「归类为人为努力」，应为「按人工投入程度标注」。

3) 'An Ex-Anthropic Researcher Wants to Fix AI’s Broken Safety Testing'
   （Wired, 16:53）
   - Ex-Anthropic 误译为「前人类」，应为「前 Anthropic 研究员」；
   - Broken 误译为「破产」，应为「失效」；
   - frontier labs 误译为「边境实验室」，应为「前沿实验室」；
   - 公司名 White Circle 被音译成「白圈」。

处理：写入人工定稿标题 + 摘要覆盖表，回写 news.json，重新生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "SeeTrue Wins Dutch Approval for AI Screening on Smiths Detection Scanner": {
        "title": "SeeTrue 获荷兰批准，其 AI 违禁品检测系统可搭载 Smiths Detection 扫描仪",
        "summary": (
            "SeeTrue 于 2026 年 12 月 8 日宣布，其自动化违禁物品检测系统（APIDS）"
            "已获得荷兰国家批准，可搭配 Smiths Detection 的 HI-SCAN 6040 CTiX 使用。"
            "该批准为使用这款安检计算机断层扫描（CT）设备的机场与安检运营商提供了"
            "另一种经 APIDS 认证的选型，新装与现有设施均可集成。"
        ),
    },
    "Suno wants to label AI music by human effort but won't explain how it measures creativity": {
        "title": "Suno 拟按人工投入程度标注 AI 音乐，却不说明如何衡量「创造力」",
        "summary": "Suno 将在未来几周陆续推出新的透明度功能。",
    },
    "An Ex-Anthropic Researcher Wants to Fix AI’s Broken Safety Testing": {
        "title": "一位前 Anthropic 研究员想要修复 AI 失效的安全测试",
        "summary": (
            "Denis Shilov 认为前沿实验室只是在做「安全表演」（safety theater），"
            "而非真正的安全测试。他认为自己的公司 White Circle 提供了另一种方案。"
        ),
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
        print("[fix_1700_1208] 已更新覆盖表:", os.path.basename(path), "改动", changed, "条")

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        vals = FINAL.get(it.get("title"))
        if not vals:
            continue
        it["title_zh"] = vals["title"]
        it["summary_zh"] = vals["summary"]
        it["translated"] = True
        it["method"] = "manual"
        hit += 1
        print("[fix_1700_1208] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1700_1208] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
