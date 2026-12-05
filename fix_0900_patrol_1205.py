# -*- coding: utf-8 -*-
"""09:00 例行巡检：对首轮抓取新增的 2 条资讯做定点人工定稿。

NLLB 机翻硬伤：
  - "frontier models" 被译成「边境车型」（应是「前沿模型」）；
  - 10-Q 延迟申报的语序错乱、术语生硬。

沿用既有流程：备份 -> 回填 data/news.json -> 写两份 JSON 覆盖表 ->
regen_overrides.py 固化到代码层 -> report.main() 重建摘要报告。
不做全量 retranslate.py，避免覆盖历史人工定稿。
"""
import json
import os
import shutil

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0900patrol1205"

FIX = {
    "OpenAI’s annualized revenue reportedly hovers at $50B": (
        "据报道，OpenAI 的年化营收徘徊在 500 亿美元左右",
        "据报道，本季度营收停滞不前，但该公司称其两款新的前沿模型出现了计费问题，广告收入可能正在改善。",
    ),
    "NVIDIA Delays 10-Q Over Financial Reporting Control Weaknesses": (
        "因财务报告内控缺陷，NVIDIA 推迟提交 10-Q 报表",
        "NVIDIA 在 2026 年 12 月 4 日提交的延迟申报通知中称，因发现财务报告内部控制存在重大缺陷，无法按时提交截至 2026 年 10 月 25 日季度的 10-Q 表格。此外，此前若干管理层控制结论及普华永道（PricewaterhouseCoopers）的相关报告也不应再被依赖。",
    ),
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    for p in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(p, p + ".bak." + STAMP)

    data = load(DATA)
    hits = 0
    for it in data["items"]:
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1

    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    report.main()

    print("[fix] 定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 总条目 %d，覆盖表 标题 %d / 摘要 %d"
          % (len(data["items"]), len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
