# -*- coding: utf-8 -*-
"""0300 巡检：人工定稿 2026-12-07 新增 1 条 NLLB 机翻硬伤。

Datadog PG Proxy：原标题被机翻成「作为 Datadog Open-Sources PG Proxy 来统一
PostgreSQL 汇聚和路由，它将提供一个统一的数据库」，摘要出现「达达多有开源」
「交易级连接组合器」等硬伤，改用符合技术语境的地道中文。

定稿写入 JSON 覆盖表 + news.json，再经 scripts/regen_overrides.py 同步代码层。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

TITLE_FIXES = {
    "Datadog Open-Sources PG Proxy to Unify PostgreSQL Pooling and Routing":
        "Datadog 开源 PG Proxy，统一 PostgreSQL 连接池与路由",
}

SUMMARY_FIXES = {
    "Datadog Open-Sources PG Proxy to Unify PostgreSQL Pooling and Routing":
        "Datadog 开源了 PG Proxy——一款用 Go 编写的 PostgreSQL 代理和事务级连接池。"
        "借助该工具，平台团队可在一个统一方案中管理连接池、路由和目标地址，"
        "无需依赖多个独立工具。PG Proxy 可部署在数千台 PostgreSQL 主机和数百个逻辑集群之前。",
}

TP = os.path.join(BASE, "data", "titles_override.json")
SP = os.path.join(BASE, "data", "summaries_override.json")
NP = os.path.join(BASE, "data", "news.json")


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    titles = load(TP)
    summaries = load(SP)
    news = load(NP)

    titles.update(TITLE_FIXES)
    summaries.update(SUMMARY_FIXES)

    n = 0
    for it in news["items"]:
        en = (it.get("title") or "").strip()
        if en in TITLE_FIXES:
            it["title_zh"] = TITLE_FIXES[en]
            it["translated"] = True
            n += 1
            print("[fix] title:", en, "=>", it["title_zh"])
        if en in SUMMARY_FIXES:
            it["summary_zh"] = SUMMARY_FIXES[en]
            it["translated"] = True
            n += 1
            print("[fix] summary:", en)

    save(TP, titles)
    save(SP, summaries)
    save(NP, news)
    print("[fix] 覆盖表标题 %d 条 / 摘要 %d 条；news.json 回填 %d 处"
          % (len(titles), len(summaries), n))


if __name__ == "__main__":
    main()
