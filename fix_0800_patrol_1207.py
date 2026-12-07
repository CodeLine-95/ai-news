# -*- coding: utf-8 -*-
"""08:00 例行巡检：人工定稿 08:00 整点抓取新增 1 条的 NLLB 机翻硬伤。

典型问题：
- 公司名「General Inference」被拆译成「推理」和「Inference 通用」；
- 投资方「Blackbird」被直译为「黑鸟」（应为风投机构名，保留原文）；
- 币种「A$7.6M」在标题中误写为「760 万美元」（应为 760 万澳元）；
- 摘要末句「run AI that none of the individual machines could run alone」
  语义被译为「这些单独的机器都无法独自运行」，主体错位（应是「AI 任务」）。

同步写入 data/news.json 与两份 JSON 覆盖表，再经
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效；
最后调用 report.py 重生成摘要报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0800patrol1207"

FIX = {
    "General Inference Raises A$7.6M Seed to Run AI on Existing Computers": (
        "General Inference 完成 760 万澳元种子轮融资，让 AI 在现有计算机上运行",
        "General Inference 于 2026 年 12 月 7 日宣布完成 760 万澳元超额认购种子轮，由 Blackbird 领投，Side Stage Ventures 与 Hivemind 参投。这家总部位于悉尼的公司正在开发技术，把人们和团队已经拥有的计算机连接起来，使其能够运行任何单台机器都无法独立承载的 AI 任务。",
    ),
}


def main():
    for f in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(f, f + ".bak." + STAMP)

    d = json.load(open(DATA, encoding="utf-8"))
    items = d["items"]
    to = json.load(open(T_OVERRIDE, encoding="utf-8"))
    so = json.load(open(S_OVERRIDE, encoding="utf-8"))

    n_item = n_to = n_so = 0
    for it in items:
        en = (it.get("title") or "").strip()
        if en not in FIX:
            continue
        zh_title, zh_sum = FIX[en]
        if it.get("title_zh") != zh_title:
            it["title_zh"] = zh_title
            n_item += 1
        if it.get("summary_zh") != zh_sum:
            it["summary_zh"] = zh_sum
            n_item += 1
        it["translated"] = True
        it["method"] = "manual"
        if to.get(en) != zh_title:
            to[en] = zh_title
            n_to += 1
        if so.get(en) != zh_sum:
            so[en] = zh_sum
            n_so += 1

    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(to, open(T_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(so, open(S_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("[fix] news.json 字段更新 %d 处 / 标题覆盖 +%d / 摘要覆盖 +%d"
          % (n_item, n_to, n_so))

    r = subprocess.run([sys.executable, os.path.join(BASE, "report.py")],
                       cwd=BASE, capture_output=True, text=True)
    print("[fix] 报告重生成 rc=%d | %s" % (r.returncode, (r.stdout or r.stderr).strip()[:200]))
    return 0 if r.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
