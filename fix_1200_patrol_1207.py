# -*- coding: utf-8 -*-
"""12:00 巡检修复：把中文译文中源站错拼的 SpaceXSI 还原为 SpaceXAI。

源站（Unite.AI / The Decoder / Simon Willison）将 SpaceXAI 拼作 SpaceXSI，
翻译沿用了错拼。英文原文保留源站拼写（供「看原文」核对），仅修正中文译文。
覆盖三层，与历史巡检一致，保证重启/重译不回退：
1) data/news.json 条目直接回填（立即生效）
2) data/titles_override.json / data/summaries_override.json（持久卷 JSON 层）
3) scripts/regen_overrides.py -> manual_overrides.py（代码层，随发布生效）
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

# 键为英文原标题，值为修正后的中文标题/摘要
FIXES = {
    "Quoting Josh Dunsterville": {
        "title_zh": "引述 Josh Dunsterville",
        "summary_zh": (
            "Josh Dunsterville 在回应「Cursor 现更名为 Grok Build」时写道："
            "Grok Build（前身为 Cursor，勿与早前的 Grok Build 混淆，现为 Grok Build 终端）"
            "由 SpaceXAI（前身为 xAI，即 XAI Corp，X（前身为 Twitter）的所有者）推出，"
            "隶属于 SpaceX。标签：grok、ai、cursor。"
        ),
    },
    "SpaceXSI Unifies Cursor and Grok Build Around a New Agents Window": {
        "title_zh": "SpaceXAI 以全新 Agents Window 整合 Cursor 与 Grok Build",
        "summary_zh": (
            "SpaceXAI 于 2026 年 11 月 30 日表示，Cursor 正在成为 Grok Build 桌面应用，"
            "其重写的 Agents Window 响应速度提升三倍。现有的 Grok Build TUI 将成为桌面应用的"
            "配套终端产品，运行改进版的 Cursor 智能体框架。核心体验保持不变：IDE、"
            "现有智能体会话和第三方模型继续照常工作。"
        ),
    },
    "SpaceXSI absorbs Cursor into Grok Build, retiring the brand it bought for $60 billion in August": {
        "title_zh": "SpaceXAI 将 Cursor 并入 Grok Build，弃用其 8 月以 600 亿美元收购的品牌",
        "summary_zh": (
            "SpaceXAI 将 Cursor 及其现有 AI 编程工具整合到新品牌 Grok Build 之下。"
            "桌面应用获得彻底重写的 Agents Window、多人协作项目与计算机使用能力。"
            "公司同时宣布计划把算力扩展至 10 GW 以上，并于 2027 年发射首颗 Starmind 卫星。"
        ),
    },
}


def main():
    path = os.path.join(DATA, "news.json")
    with open(path, encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"] if isinstance(db, dict) else db
    changed = 0
    for it in items:
        en = (it.get("title") or "").strip()
        if en in FIXES:
            fx = FIXES[en]
            it["title_zh"] = fx["title_zh"]
            it["summary_zh"] = fx["summary_zh"]
            it["translated"] = True
            it["method"] = "nllb+manual"
            changed += 1
            print("fixed:", it.get("date"), it.get("time"), en)

    tpath = os.path.join(DATA, "titles_override.json")
    spath = os.path.join(DATA, "summaries_override.json")
    tov = json.load(open(tpath, encoding="utf-8")) if os.path.exists(tpath) else {}
    sov = json.load(open(spath, encoding="utf-8")) if os.path.exists(spath) else {}
    for en, fx in FIXES.items():
        tov[en] = fx["title_zh"]
        sov[en] = fx["summary_zh"]
    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(tov, f, ensure_ascii=False, indent=2)
    with open(spath, "w", encoding="utf-8") as f:
        json.dump(sov, f, ensure_ascii=False, indent=2)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print("changed:", changed, "/", len(FIXES))
    print("title overrides:", len(tov), "summary overrides:", len(sov))


if __name__ == "__main__":
    main()
