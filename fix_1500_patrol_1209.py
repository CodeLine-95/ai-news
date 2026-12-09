# -*- coding: utf-8 -*-
"""2026-12-09 15:00 例行巡检：修复 SpaceXAI 源站拼写错误残留。

源站把 SpaceXAI 拼作 SpaceXSI，校验器 validate_run.py 的 KNOWN_BAD 规则
要求中文译文还原为 SpaceXAI。本条 2026-12-08 15:19 的资讯标题与摘要
仍残留 SpaceXSI，且覆盖表（JSON + 代码层）中也是错误值，导致每轮调度
应用覆盖时再次写回错误译文。此处一次性修正：
  - data/titles_override.json / data/summaries_override.json
  - data/news.json 对应条目的 title_zh / summary_zh
随后由 scripts/regen_overrides.py 同步到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

EN_TITLE = "SpaceXSI Sued Over Alleged Use of Millions of Times Works for Grok"

FIX = {
    "title": "《纽约时报》起诉 SpaceXAI，指控其用数百万篇时报作品开发 Grok",
    "summary": "《纽约时报》公司于 2026 年 12 月 7 日在美国加州北区联邦地区法院对 SpaceX Super Intelligence LLC（即 SpaceXAI）提起诉讼，指控其未经授权使用数百万件受版权保护的《纽约时报》作品开发 Grok，并在聊天机器人回答中复制新闻内容。诉状将训练阶段的复制与实时检索回答分开主张，要求销毁包含时报作品的模型与训练集，并追究赔偿。",
}


def main():
    # 1) 覆盖表
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        old = d.get(EN_TITLE)
        d[EN_TITLE] = FIX[key]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_1500] 覆盖表更新 %s: %s -> %s" % (
            os.path.basename(path),
            "命中" if old else "新增",
            FIX[key][:40],
        ))

    # 2) 数据文件
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        if it.get("title") != EN_TITLE:
            continue
        it["title_zh"] = FIX["title"]
        it["summary_zh"] = FIX["summary"]
        it["translated"] = True
        it["method"] = "manual_patrol_1500_1209"
        hit += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1500] 数据回写 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
