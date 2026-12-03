# -*- coding: utf-8 -*-
"""14:00 例行巡检：人工定稿本轮新增及历史误译条目。

- 新增条目「Quoting Matthew Prince」：NLLB 把人名 Prince 误译为「王子」，
  且摘要为直译的引语碎片，已按原文与来源上下文定稿。
- 4 条历史条目把公司名 Anthropic 误译为「人类」（词根义），一并回填。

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
STAMP = "1400patrol1203"

FIX = {
    "Quoting Matthew Prince": {
        "title_zh": "引用马修·普林斯：加密系统亟需迁移至后量子标准",
        "summary_zh": (
            "Simon Willison 引用 Cloudflare CEO 马修·普林斯（Matthew Prince）对 Amazon、"
            "Anthropic、Apple、Cloudflare、Google、Microsoft、OpenAI 与 Oracle 联合声明的评论："
            "「不要忽视这件事，也不要低估它。是的，我们已就某事听取了简报；是的，这非同小可；"
            "不，我们暂时还不能给出全部细节。但把加密系统迁移到后量子"
            "（也许更恰当地说是『后 AI』）标准已刻不容缓。」"
        ),
    },
    "Anthropic Outlines Its AI-Powered Code Review Process for Claude Code": {
        "title_zh": "Anthropic 介绍 Claude Code 的 AI 驱动代码审查流程",
        "summary_zh": (
            "Anthropic 概述了 Claude Code 团队如何处理代码审查：随着 AI 智能体越来越多地为代码库贡献代码，"
            "该方法依赖多层自动验证、AI 驱动的审查以及基于风险的人工审批，"
            "目标是在不增加回归问题或生产事故的前提下减少人工审查时间。"
        ),
    },
    "Claude Meetings lets Anthropic's AI join your video calls": {
        "title_zh": "Claude Meetings 让 Anthropic 的 AI 加入你的视频会议",
        "summary_zh": (
            "Anthropic 正把 Claude 直接带入视频通话。Claude Meetings 可加入 Google Meet 会话，"
            "并实时创建文档、白板与会议纪要。该功能面向团队版与企业版开启测试，后续将支持更多平台。"
        ),
    },
    "TeraWulf Lines Up Google Backstop for Anthropic’s Kentucky AI Campus": {
        "title_zh": "TeraWulf 为 Anthropic 肯塔基 AI 园区引入 Google 提供担保支持",
        "summary_zh": (
            "TeraWulf 于 2026 年 11 月 4 日宣布，Google LLC 已同意为 Anthropic 在肯塔基州哈韦斯维尔"
            "「Justified Data Campus」的部分租约义务提供担保，支持与约 190 亿美元合约租金承诺相关的债务融资。"
            "TeraWulf 同时与 Fluor Enterprises 就园区三栋建筑签署了最终建设协议。"
        ),
    },
    "On theCUBE Pod: Stock market gets the jitters and Anthropic files IPO": {
        "title_zh": "On theCUBE Pod：股市动荡不安，Anthropic 提交 IPO 申请",
        "summary_zh": (
            "上周五的 theCUBE Pod 节目中，纽约证券交易所的喧嚣清晰可闻，市场对 AI 泡沫的担忧不断升温。"
            "包括 Intel、Alphabet、Amazon、CoreWeave 与 Fortinet 在内的多家科技公司股价下跌，"
            "显示投资者可能对这些 AI 基础设施投入心存疑虑。"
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新")
    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
