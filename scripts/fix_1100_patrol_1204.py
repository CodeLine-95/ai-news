# -*- coding: utf-8 -*-
"""11:00 巡检：定稿本轮新增 2 条 NLLB 机翻硬伤。

11:00 整点抓取新增 2 条（2026-12-04 10:18 / 10:30）。机翻把
multimodal→多动机、Anthropic→人类赛事、Fast Entry→快进、reconstitution→复制，
语义与专名均已崩坏。本脚本把人工定稿合并进 data/ 的 JSON 覆盖表并回填
news.json，随后由 scripts/regen_overrides.py 同步到代码层 manual_overrides.py。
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
SUFFIX = ".bak.1100patrol1204"

FIXES = [
    {
        "title": "Qwen4-35B-A3B Brings 1M-Token Multimodal AI to Local Machines",
        "title_zh": "Qwen4-35B-A3B 将 100 万 Token 上下文的多模态 AI 带到本地机器",
        "summary_zh": (
            "Hugging Face 于 2026 年 12 月 4 日宣布，阿里巴巴 Qwen 团队以 Apache-2.0 许可发布 "
            "Qwen4-35B-A3B。该模型可接受文本、图像和视频并生成文本，原生支持 100 万 token "
            "上下文窗口，同时在本地与生产推理框架中获得上线支持。该版本结合约 350 亿主参数与"
            "每 token 约 38 亿激活参数，另有 205 亿参数构成逐层 n-gram 嵌入表，总参数量约 560 亿。"
            "量化版本以及按需读取该嵌入表（而非将其全部载入内存）的选项，使部分 Mac 电脑也能运行该模型。"
        ),
    },
    {
        "title": "Anthropic Set for December Nasdaq-100 Debut Under Accelerated Rules",
        "title_zh": "Anthropic 或将按加速规则于 12 月纳入纳斯达克 100 指数",
        "summary_zh": (
            "纳斯达克于 2026 年 12 月 3 日宣布，AI 公司 Anthropic, PBC 将于 2026 年 12 月 21 日"
            "开盘前纳入纳斯达克 100 指数，适用针对符合条件的新上市公司的「快速纳入」条款。"
            "此次纳入属于年度 12 月指数成分股调整，而非单独的指数变动。包括其他新增与剔除在内的"
            "完整调整结果，计划于 2026 年 12 月 11 日收盘后公布。"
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
