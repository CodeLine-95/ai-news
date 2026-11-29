# -*- coding: utf-8 -*-
"""00:00 例行巡检：修复 NLLB 硬伤 5 条（含新增批次 3 条）。"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

TITLE_FIX = {
    "Rocket, an Indian rival to Lovable and Replit, is shutting down":
        "印度版 Lovable / Replit 竞争对手 Rocket 即将关停",
    "How Amplitude ships product improvements in 1–2 days with OpenAI":
        "Amplitude 如何借助 OpenAI 在 1–2 天内交付产品改进",
    "Lovable Builds Realtime Service to Centralize Data Permissions":
        "Lovable 构建实时服务，集中管理数据权限",
    "PagerDuty debuts Paige AI agent with renamed PD Reliability Platform and PD Labs":
        "PagerDuty 推出 Paige AI 智能体，并将产品更名为 PD Reliability Platform 与 PD Labs",
}

SUMMARY_FIX = {
    "Rocket, an Indian rival to Lovable and Replit, is shutting down":
        "获 Accel 与 Salesforce Ventures 投资的 Rocket 表示，在投资人取消既定融资轮后，公司仅剩数月现金流，因而决定关停。Rocket 被视为印度本土对标 Lovable 与 Replit 的 AI 编程平台。",
    "How Amplitude ships product improvements in 1–2 days with OpenAI":
        "Amplitude 主要基于 OpenAI 模型构建了主动式产品智能体 Wave：它负责判断该做什么、协助团队用编码智能体交付改动，并衡量改动带来的实际影响，从而把产品改进周期压缩到 1–2 天。",
    "Lovable Builds Realtime Service to Centralize Data Permissions":
        "Lovable 于 2026 年 11 月 9 日表示，随着自研服务 Lovable Realtime 全面上线，其前端已完全脱离 Firestore。该服务集中处理授权，在 30 天测量期内峰值并发订阅数达 206 万；此次迁移把访问与可见字段的判定权收归 Lovable 的 Go 后端。",
    "PagerDuty debuts Paige AI agent with renamed PD Reliability Platform and PD Labs":
        "运营管理软件公司 PagerDuty 今日发布 Paige——一款面向站点可靠性工程的 AI 智能体，定位为运营与工程团队的成员。Paige 运行在公司的旗舰产品之上，该产品即日起更名为 PD Reliability Platform。",
}


def main():
    fp = os.path.join(DATA, "news.json")
    with open(fp, encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"] if isinstance(db, dict) else db

    hit = 0
    for it in items:
        t = it.get("title", "")
        if t in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[t]
            it["translated"] = True
            it["method"] = "nllb+manual"
            hit += 1
            print("title fixed:", it["date"], it["time"], t[:50])
        if t in SUMMARY_FIX:
            it["summary_zh"] = SUMMARY_FIX[t]
            it["translated"] = True
            it["method"] = "nllb+manual"

    for name, patch in (("titles_override.json", TITLE_FIX), ("summaries_override.json", SUMMARY_FIX)):
        p = os.path.join(DATA, name)
        with open(p, encoding="utf-8") as f:
            ov = json.load(f)
        ov.update(patch)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(ov, f, ensure_ascii=False, indent=2)

    with open(fp, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print("fixed titles:", hit, "/ expected", len(TITLE_FIX))


if __name__ == "__main__":
    main()
