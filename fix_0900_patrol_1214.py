# -*- coding: utf-8 -*-
"""09:00 例行巡检：人工定稿 1 条 NLLB 误译新增条目。

沙箱休眠恢复后调度器在 09:22 补抓，新增 1 条已由 NLLB 翻译但存在硬伤：
- "shot-scraper" 被误译成 "Shoot-scraper" / "镜头剪辑"；
- "easy for agents to write, after first reading ... --help output to learn
  the syntax" 被译成"智能体轻松地写，在第一次阅读镜头剪辑视频后 - 帮助输出学习语法"，
  语义不通。

全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：基于英文原文重写标题与摘要，
写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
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
STAMP = "0900patrol1214"

FIX = {
    "shot-scraper video, to help agents make videos of their work (Datasette Advent Day 13)": {
        "title_zh": "shot-scraper video：帮助智能体录制工作视频（Datasette Advent 第 13 天）",
        "summary_zh": (
            "今年早些时候，我为 shot-scraper CLI 工具新增了 video 命令，可从终端对网页截取"
            "屏幕截图并与之交互。shot-scraper video 使用 YAML 格式来描述录制视频时要在网站上"
            "执行的一系列操作。该格式专为智能体编写而设计——智能体先阅读 shot-scraper video 的"
            " --help 输出以学习语法，随后即可轻松上手。"
        ),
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
            fx = FIX[key]
            it["title_zh"] = fx["title_zh"]
            it["summary_zh"] = fx["summary_zh"]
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

    print("[fix] 回填 %d 条人工定稿到 news.json；覆盖表已更新" % fixed, flush=True)
    if fixed != len(FIX):
        print("[fix] 警告：期望 %d 条，实际命中 %d 条" % (len(FIX), fixed), flush=True)

    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")], check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
