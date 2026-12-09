# -*- coding: utf-8 -*-
"""2026-12-09 12:00 例行巡检：人工定稿本轮整点抓取新增的 2 条资讯。

NLLB 把 "binary code" 误译为「二元代码」、把会议环节名
"Don't Wait for AGI" 整句错译，另一条标题语序完全错乱。
逐条核对英文原文后定稿标题与摘要，回写 news.json + JSON 覆盖表，
再由 scripts/regen_overrides.py 固化到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "OpenAI Plans Binary Scanning Service to Find and Fix Device Flaws": {
        "title": "OpenAI 计划推出二进制扫描服务，发现并修复设备缺陷",
        "summary": "OpenAI 计划向企业提供一项服务，利用 AI 在二进制代码中查找并修复缺陷，包括运行联网设备的固件。联合创始人兼总裁 Greg Brockman 在 Fortune 录制的 Brainstorm AI 发言中表示：「我们计划推出一项二进制扫描服务」，并称合作伙伴的扩展与接入已启动。这番话出自「Don't Wait for AGI」（别等 AGI）环节；Fortune 官方会议页面将该环节标注为 2026 年 12 月 8 日。",
    },
    "OpenAI Details AI-Assisted Response to Critical NemesIIS Flaw": {
        "title": "OpenAI 详述借助 AI 应对关键漏洞 NemesIIS 的过程",
        "summary": "在微软发布针对关键 .NET Framework 漏洞的修复之前，OpenAI 与 Searchlight Cyber 利用 AI 梳理 NemesIIS 在微软产品中的影响范围，并准备临时防御措施。OpenAI 于 2026 年 12 月 8 日披露，两家公司此前在 12 月 2 日向微软提交联合报告，随后开展了协同应对。",
    },
}


def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_1200_1209] 更新覆盖表:", os.path.basename(path), "改动", changed)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        vals = FINAL.get(it.get("title"))
        if not vals:
            continue
        it["title_zh"] = vals["title"]
        it["summary_zh"] = vals["summary"]
        it["translated"] = True
        it["method"] = "manual_patrol_1200_1209"
        hit += 1
        print("[fix_1200_1209] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1200_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
