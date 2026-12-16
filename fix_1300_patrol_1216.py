# -*- coding: utf-8 -*-
"""13:00 例行巡检：定点修复 3 条存量机翻硬伤（NLLB 直译缺陷）。

- "Using Fly Sprites ..." -> 标题误译为「飞用 Sprites」，Fly 被拆成动词「飞用」
- "datasette-agent-sandbox-sprites 0.1a0" -> 误译为「数据集团智能体沙盒喷泉」，包名应保留
- "Muse AI now has a Windows app" -> Muse 被误译为「斯」，标题残缺

按英文原题回填到 news.json 与 titles_override.json / summaries_override.json，
method 标为 manual，避免全量 retranslate.py 覆盖 2790+ 条已有人工定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

FIXES = [
    {
        "id": "a86c8c3daf5299a27123b491784b7eab",
        "title": "Using Fly Sprites as a sandboxed code execution environment for Datasette Agent (Advent Day 15)",
        "title_zh": "用 Fly Sprites 作为 Datasette Agent 的沙盒代码执行环境（Advent Day 15）",
        "summary_zh": "Fly.io 今日发布 Sprites 2.0——其 Sprites 沙盒产品的升级版，我早在今年 1 月就写过它。我一直在寻找为 Datasette Agent 增加沙盒代码执行的方法，以支持导入任意数据、运行仅靠 SQL 查询无法表达的数据清理操作等场景。今天的视频演示了全新的 datasette-agent-sandbox-sprites 插件，这是我计划中的通用 datasette-agent-sandbox 抽象的首个后端。免责声明：Fly.io 过去曾赞助过我的工作，但我对 Sprites 的兴趣是独立的，本视频也未因此获得报酬，我不做赞助内容。",
    },
    {
        "id": "20e4a807d73061fff70cf0a9dfef44e7",
        "title": "datasette-agent-sandbox-sprites 0.1a0",
        "title_zh": "datasette-agent-sandbox-sprites 0.1a0 发布",
        "summary_zh": "发布：datasette-agent-sandbox-sprites 0.1a0。这是 Datasette Agent 的一个全新插件，可让你的智能体会话在由 Fly 新推出的 Sprites 2.0 驱动的沙盒中执行代码。详情见今天的视频演示。",
    },
    {
        "id": "c8b9e62971f147d9d095db9e57d16a20",
        "title": "Muse AI now has a Windows app",
        "title_zh": "Muse AI 现已推出 Windows 应用",
        "summary_zh": "Meta 现正为其热门 AI 智能体 Muse 推出 Windows 应用，用户可从微软商店下载。Meta 早在 10 月就承诺 Windows 版 Muse 即将推出，正式上线距其 9 月发布 Mac 版已数月。（Mac 版的上线比 Muse 本身发布晚了一周多。）据 Windows Central 报道，这款新应用是完整的 Windows 原生应用，而非渐进式网页应用（PWA），同时支持 x64 与 ARM64 机型。你可授予该应用使用电脑的权限，但这些权限是可选的。",
    },
]


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def main():
    news = load("data/news.json")
    tov = load("data/titles_override.json")
    sov = load("data/summaries_override.json")
    items = news["items"] if isinstance(news, dict) else news
    idx = {it.get("id"): it for it in items}
    hit = 0
    for fix in FIXES:
        it = idx.get(fix["id"])
        if not it:
            print("MISS id:", fix["id"])
            continue
        it["title_zh"] = fix["title_zh"]
        it["summary_zh"] = fix["summary_zh"]
        it["translated"] = True
        it["method"] = "manual"
        tov[fix["title"]] = fix["title_zh"]
        sov[fix["title"]] = fix["summary_zh"]
        hit += 1
        print("FIXED:", fix["id"], fix["title_zh"])
    dump("data/news.json", news)
    dump("data/titles_override.json", tov)
    dump("data/summaries_override.json", sov)
    print("定点定稿回填:", hit, "条")


if __name__ == "__main__":
    main()
