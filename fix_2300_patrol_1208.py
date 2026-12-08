# -*- coding: utf-8 -*-
"""2026-12-08 23:00 例行巡检：人工定稿 1 条 NLLB 反复翻译失败的条目。

条目：HERE launches app store...（SiliconANGLE, 21:00）。服务自动重试队列
未能翻译该条，采用人工定稿，回写 news.json + JSON 覆盖表，并再生成代码层
manual_overrides.py，确保本地与线上（持久卷 data/）一致。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "HERE launches app store to bring asset managers’ AI into their everyday applications": {
        "title": "HERE 推出应用商店，把资产管理机构的 AI 带入日常应用",
        "summary": "企业浏览器公司 HERE Enterprise Inc. 于 2026 年 12 月 8 日宣布推出 HERE for Capital Markets——一个面向资产管理机构和对冲基金的应用商店，把他们现有的 AI 能力嵌入每天使用的应用程序中。HERE for Capital Markets 旨在解决买方机构普遍存在的一处脱节问题。",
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
        print("[fix_2300_1208] 更新覆盖表:", os.path.basename(path), "改动", changed)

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
        it["method"] = "manual"
        hit += 1
        print("[fix_2300_1208] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_2300_1208] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
