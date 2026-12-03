# -*- coding: utf-8 -*-
"""00:00 例行巡检：人工定稿 6 条 NLLB 误译条目。

本轮 00:00 整点抓取新增 11 条，调度器已用 NLLB 完成翻译，但部分条目
存在金额单位错误（$250M 误译为 250 亿美元、$50M 误译为 50 亿美元）、
人名/公司名误译（Jensen Huang→胡安、Vendavo→文达沃、Pangram→潘格拉姆）、
词义错误（hands-free→手动免费、margin leakage→利泄露、channel→道）。
全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：基于英文原文重写标题与摘要。

定稿写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0000patrol1204"

FIX = {
    "Pangram Raises $50M Series A at $250M Valuation to Expand AI Detection": {
        "title_zh": "Pangram 以 2.5 亿美元估值完成 5000 万美元 A 轮融资，扩展 AI 检测能力",
        "summary_zh": (
            "AI 检测公司 Pangram 于 2026 年 12 月 3 日宣布，已由 Andreessen Horowitz 领投完成"
            " 5000 万美元 A 轮融资，估值达 2.5 亿美元。Menlo Ventures、Haystack、ScOp、"
            "Script Capital 和 Cadenza 亦参与本轮。联合创始人兼首席执行官 Max Spero 表示，"
            "资金将用于推进文本、图像和视频的 AI 检测技术。Pangram 由来自 Tesla 与 Google 的"
            " AI 研究人员于 2023 年在布鲁克林创立。"
        ),
    },
    "Warren tears into Nvidia’s Huang over China chip sales and Trump ties": {
        "title_zh": "沃伦就对华芯片销售及与特朗普政府关联猛烈抨击英伟达黄仁勋",
        "summary_zh": (
            "参议员伊丽莎白·沃伦（马萨诸塞州民主党人）猛烈抨击英伟达首席执行官黄仁勋，"
            "指责其在对华芯片销售中存在欺诈行为，并与特朗普政府存在关联，将这一争议定性为"
            "国家安全与政治腐败丑闻。"
        ),
    },
    "Huang Says NVIDIA Is Investigating Megaspeed Diversion Questions": {
        "title_zh": "黄仁勋称 NVIDIA 正在调查 Megaspeed 芯片转运问题",
        "summary_zh": (
            "在 2026 年 12 月 3 日参议院银行委员会听证会的书面证词中，NVIDIA 首席执行官黄仁勋"
            "表示，公司将继续调查有关 Megaspeed 以及可能向中国转运芯片的问题，并配合任何"
            "政府调查。这场名为「保护美国 AI 优势：美国出口管制监督」的全体委员会听证会以"
            "公开会议与混合形式举行，黄仁勋被列为主要证人。"
        ),
    },
    "Dew’s new web browser is an Arc alternative with AI agents": {
        "title_zh": "Dew 推出新网页浏览器，作为搭载 AI 智能体的 Arc 替代品",
        "summary_zh": (
            "Dew 的新浏览器是一款搭载 AI 智能体、可替代 Arc 的产品，目前仅支持 Mac，"
            "后续计划支持 Linux 和 Windows。"
        ),
    },
    "Vendavo Connects Gong Calls to Quoting and Adds AI Rebate Analysis": {
        "title_zh": "Vendavo 将 Gong 通话接入报价流程，并新增 AI 返利分析",
        "summary_zh": (
            "Vendavo 于 2026 年 12 月 3 日发布 12 月产品更新，推出原生集成，使销售代表能够"
            "根据 Gong 通话转录内容创建报价，并新增 AI 返利助手用于排查利润流失问题。"
            "本次更新还把 AI 与自动化能力扩展到价格优化、渠道数据管理和分析等领域。"
            "Vendavo Quoting 与 Gong 的集成可将通话中讨论的产品、数量和条款直接转入 Vendavo 报价。"
        ),
    },
    "Ford Details In-House Hands-Free Driving System for Fathom Truck": {
        "title_zh": "福特详解 Fathom 卡车自研的免手驾驶系统",
        "summary_zh": (
            "福特于 2026 年 12 月 3 日宣布，其 2027 款 Fathom 电动卡车起售价计划为 28,350 美元，"
            "并将搭载由全资子公司 Latitude AI 主导开发的自有先进驾驶系统。在上市时，Fathom "
            "可在符合条件的蓝色区域（Blue Zones）内实现高速公路从入口到出口的免手驾驶。"
            "该起售价不含 1,595 美元的目的地及配送费、税费和其他费用。"
        ),
    },
}


def backup(path):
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
