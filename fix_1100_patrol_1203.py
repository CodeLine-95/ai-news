# -*- coding: utf-8 -*-
"""11:00 例行巡检：人工定稿 11:00 新增的 OpenAI/Cursor 条目。

11:00 抓取周期净增 1 条（10:10 TechCrunch），NLLB 译文出现语义硬伤：
  - title: "reverses Cursor cutoff" 被译为「推翻了 Cursor 截止日期」，
    实际含义是撤回/终止对 Cursor 的停用计划；
  - summary 句式生硬（「尽管…长久而艰难的历史」）。
本脚本把人工定稿写入 news.json 与两覆盖表，并重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "1100patrol1203"

FIX = {
    "OpenAI reverses Cursor cutoff after new deal with SpaceX": {
        "title_zh": "OpenAI 与 SpaceX 达成新协议，撤回终止 Cursor 模型供应的决定",
        "summary_zh": "尽管两家公司领导人此前关系长期紧张且一波三折，OpenAI 最终还是决定不放弃 Cursor。",
    },
}


def backup(path):
    shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新")
    # 重建报告，保持与数据一致
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
