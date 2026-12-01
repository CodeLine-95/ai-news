# -*- coding: utf-8 -*-
"""05:00 巡检：定稿本轮 8 条 NLLB 机翻中的专名与语义硬伤。

本轮 05:00 整点抓取新增 8 条（2026-12-02 03:50~04:50）。机翻把
SpaceX→太空 X、Neuralink→神经链接、Bloom→布鲁姆、Starmind→星脑、
AT Protocol→AT 协议等专名误译，并把 AWS Strands 标题译成
「AWS Strands Team 开源厂商为自主驾驶工程工作提供开源厂商」等语义崩坏。
本脚本把人工定稿合并进 data/ 的 JSON 覆盖表并回填 news.json，随后由
scripts/regen_overrides.py 同步到代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")
SUFFIX = ".bak.0500patrol1202"

FIXES = [
    {
        "title": "AWS Strands Team Open Sources Factory Agents for Autonomously Driven Engineering Work",
        "title_zh": "AWS Strands 团队开源 Factory Agents，面向自主驱动的工程工作",
        "summary_zh": (
            "AWS 的 Strands 团队开源了 Strands Factory——一个基于 Strands Harness 与 Harness SDK "
            "构建的「软件工厂」参考架构。Arron Bailiss 与 Murat Kaan Meral 将其描述为一套自主智能体系统，"
            "可承担日常工程工作，例如问题分类、复现缺陷、编写修复、审查拉取请求以及定期的代码库整理。"
        ),
    },
    {
        "title": "Meta’s Muse Charm is officially on sale",
        "title_zh": "Meta 的 Muse Charm 正式开售",
        "summary_zh": (
            "这家社交媒体巨头的新系列 AI 可穿戴设备正式上市，是今年价格较高的圣诞小礼物之一。"
        ),
    },
    {
        "title": "SpaceX wants to power Starmind data center by skirting major source air pollution regulations",
        "title_zh": "SpaceX 拟规避主要污染源空气污染法规，为 Starmind 数据中心供电",
        "summary_zh": (
            "SpaceX 将采购超过 13000 套 Bloom 燃料电池为 Starmind 供电，但空气污染法规可能会阻碍该计划。"
        ),
    },
    {
        "title": "Amazon pitches open-weight model Ergo against China's top AI, but restricts resellers above $20 million",
        "title_zh": "亚马逊推开放权重模型 Ergo 对标中国顶尖 AI，但限制营收超 2000 万美元的转售方",
        "summary_zh": (
            "亚马逊正将其新的开放权重模型 Ergo 定位为美国对标中国领先开放模型（如 Kimi K3.1 Pro）的答案。"
            "据亚马逊称，Ergo 在 DeepSWE（74.2%）与 FrontierSWE v2（31.5%）等编码基准上领先美国开放权重模型，"
            "但略逊于中国顶级模型。不过其许可证并非完全开放：营收超过 2000 万美元的 AI 提供商需要与亚马逊另行签订协议。"
        ),
    },
    {
        "title": "Google is finally showing website owners how much traffic AI-powered search actually sends them",
        "title_zh": "Google 终于向网站所有者展示 AI 搜索究竟为他们带来多少流量",
        "summary_zh": (
            "Google 正在为搜索控制台新增四项功能，首次让发布商与品牌能够详细跟踪其内容在 AI 概览和 AI 模式中的表现。"
            "AI 查询组可展示生成式 AI 功能的展示份额、点击量与点击率。新的 AI 报告覆盖 YouTube、Instagram、TikTok 和 X，"
            "而资源组（Property Groups）可将所有渠道整合进一份总览。"
        ),
    },
    {
        "title": "Elon Musk’s Neuralink Widens Its Lead in the Brain Implant Race",
        "title_zh": "埃隆·马斯克的 Neuralink 在脑植入物竞赛中扩大领先优势",
        "summary_zh": (
            "该公司已获得美国 FDA 批准，将启动首项针对可植入式脑机接口的关键性试验，这是迈向商业化的重要一步。"
        ),
    },
    {
        "title": "AT Protocol: The Spaces Public Beta is Now Live",
        "title_zh": "AT Protocol：Spaces 公开测试版现已上线",
        "summary_zh": (
            "AT Protocol——Bluesky 所使用的开放协议标准与网络——迎来一项重大新功能。到目前为止，"
            "你在 AT Protocol 上发布的所有内容都是公开的（并在公共网络中被广泛镜像）。"
            "这项新工作引入了一种私密及选择性共享数据的模型：Spaces 扩展了开放的社交互联网，"
            "它提供了一种构建应用的方式，让任何人都可以与特定群体（而非整个公共互联网）共享数据。"
            "一个 Space 可以像日记一样私密，也可以像数千甚至数百万人的社区一样庞大。"
            "你的数据仍存放在自己的 PDS（个人数据服务器）上，其中由 Bluesky 托管的免费 bsky.social 目前最为流行。"
        ),
    },
    {
        "title": "There’s a lot of open-source robotics data all of a sudden",
        "title_zh": "开源机器人数据突然大量涌现",
        "summary_zh": (
            "在 Hugging Face 半年度《开源现状》报告中，有一项数据格外醒目：分享机器人数据的用户数量大幅增长。"
        ),
    },
]


def merge(path, updates, suffix):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    shutil.copyfile(path, path + suffix)
    before = len(data)
    data.update(updates)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix] %s: %d -> %d" % (os.path.basename(path), before, len(data)))


def main():
    with open(NEWS, "r", encoding="utf-8") as f:
        news = json.load(f)
    items = news.get("items", [])
    title_updates = {}
    summary_updates = {}
    total_hits = 0
    shutil.copyfile(NEWS, NEWS + SUFFIX)

    for fix in FIXES:
        hits = [it for it in items if (it.get("title") or "").strip() == fix["title"]]
        if not hits:
            raise SystemExit("[fix] 未找到目标条目，终止: " + fix["title"])
        en = hits[0]["title"].strip()
        title_updates[en] = fix["title_zh"]
        summary_updates[en] = fix["summary_zh"]
        for it in hits:
            it["title_zh"] = fix["title_zh"]
            it["summary_zh"] = fix["summary_zh"]
            it["translated"] = True
            it["method"] = "nllb+manual"
            total_hits += 1

    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False, indent=2)
    merge(T_JSON, title_updates, SUFFIX)
    merge(S_JSON, summary_updates, SUFFIX)

    import report
    report.main()
    print("[fix] 已回填 %d 条并重建摘要报告" % total_hits)


if __name__ == "__main__":
    main()
