# -*- coding: utf-8 -*-
"""17 点巡检：定稿 2 条 17:00 整点抓取新增条目的 NLLB 机翻硬伤。

  1) 'UBTECH Introduces Walker S3 as Its New Industrial Humanoid Robot'
     「UBTECH / Walker S3」被生硬音译成「UBTECH / 沃克 S3」，
     「describing lighter movement, faster responses ...」句式欧化，
     人工定稿为通顺中文并保留产品型号原文。
  2) 'Pinecone Introduces Open Source Vector Search Extension for PostgreSQL'
     品牌名 Pinecone 被音译成「皮纳科恩」，摘要中出现「松 cone」、
     「定量化的 IVF 指数」「过器」等错译；人工定稿修正品牌名、
     RaBitQ 量化、IVF 索引、过滤时机等技术术语。

写回 JSON 覆盖表与 data/news.json，再运行 scripts/regen_overrides.py
同步到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = [
    (
        "UBTECH Introduces Walker S3 as Its New Industrial Humanoid Robot",
        "优必选发布新一代工业人形机器人 Walker S3",
        "优必选（UBTECH Robotics）于 2026 年 11 月 29 日通过微博公告正式推出新一代工业人形机器人 "
        "Walker S3，称其动作更轻盈、响应更快、任务执行更稳定、决策更智能。此次工业版发布之前，"
        "该机器人曾公开演示过移动能力。",
    ),
    (
        "Pinecone Introduces Open Source Vector Search Extension for PostgreSQL",
        "Pinecone 发布 PostgreSQL 开源向量搜索扩展 pg_pinecone",
        "Pinecone 宣布推出开源 PostgreSQL 扩展 pg_pinecone，可在现有 pgvector 列上添加向量搜索能力，"
        "无需注册 Pinecone 账户。其原生引擎采用 RaBitQ 量化的 IVF 索引，并在搜索过程中（而非候选检索"
        "之后）应用过滤条件，解决了 pgvector 的 HNSW 方法在选择性查询场景下的局限。",
    ),
]


def main():
    for en, zh_title, zh_summary in FIXES:
        for path, val in ((T_JSON, zh_title), (S_JSON, zh_summary)):
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
            if d.get(en) != val:
                d[en] = val
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(d, f, ensure_ascii=False, indent=2)
                print("[fix_1700] 已更新覆盖表:", os.path.basename(path), "|", en[:50])

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        for en, zh_title, zh_summary in FIXES:
            if it.get("title") == en:
                it["title_zh"] = zh_title
                it["summary_zh"] = zh_summary
                it["translated"] = True
                it["method"] = "nllb+manual"
                hit += 1
                print("[fix_1700] 已回写:", en[:60])
    if hit:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("[fix_1700] 已回写 news.json，命中条目:", hit)
    else:
        print("[fix_1700] 未命中条目，未改动数据")


if __name__ == "__main__":
    main()
