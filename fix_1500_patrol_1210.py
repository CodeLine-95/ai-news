# -*- coding: utf-8 -*-
"""2026-12-10 15:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

本轮 15:00:11 整点抓取新增 1 条（Unite.AI 13:01）：
    Q4 Adds AI That Traces Analyst Estimates Back to Their Sources
硬伤：Q4（投资者关系技术公司名）与 Adds AI 被译成混乱语序
      「Q4 Adds AI 追踪分析师估计的数据回到他们的来源」；
      analyst estimates→「分析师估计的数据」、sources→「来源」搭配生硬；
      摘要「和，如有，单个电子表单」为典型机翻病句。
逐条定稿后写覆盖表并回写 news.json、重生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Q4 Adds AI That Traces Analyst Estimates Back to Their Sources": {
        "title": "Q4 新增 AI 功能，可将分析师预估追溯至其信息来源",
        "summary": "Q4 的投资者关系助理可将分析师预测的解读关联到原始研究资料，并在适用情况下关联到电子表格中的单个单元格。",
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
        print("[fix_1500] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    for it in data["items"]:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
            it["method"] = "manual"
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1500] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
