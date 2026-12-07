# -*- coding: utf-8 -*-
"""09:00 例行巡检：人工定稿 09:00 整点抓取新增 2 条的 NLLB 机翻硬伤。

1) Moore Threads（摩尔线程）：
   - 公司名被拆译为「线程……摩尔 GPU」，应为「摩尔线程」；
   - 「racked and powered on」被译为「架子上装了，并被电动了」，语义崩坏，
     应为「上架并通电」；
   - 「customer-led AI computing cluster」译为「客户带领的 AI 计算集群」，
     应为「客户主导的 AI 计算集群」。
2) South Korea's Procurement Service：
   - 标题「资助了 26%的预算增加的 AI 项目」语序崩坏，
     应为「2027 年预算增加 26%，将资助 AI 项目」；
   - 「Public Procurement Service」应为「公共采购厅」；
   - 「374.9 billion won」应为「3749 亿韩元」。

同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化到代码层 manual_overrides.py，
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
STAMP = "0900patrol1207"

FIX = {
    "Moore Threads Delivers 20,000 GPUs in Its Largest Single-Cluster Batch": (
        "摩尔线程单批次交付 2 万块 GPU，为其最大规模单一集群订单",
        "根据摩尔线程 2026 年 12 月 7 日发布的自愿性公告，该公司已完成向单一客户主导的 AI 计算集群交付 20,000 块 MTT S5000 GPU，这是其迄今向此类设施单批次交付规模最大的一次。未具名客户表示，所有设备均已上架并通电，这标志着集群建设取得进展，而非对集群训练性能的基准测试。",
    ),
    "South Korea’s Procurement Service Funds AI Projects in 26% Budget Rise": (
        "韩国公共采购厅 2027 年预算增加 26%，将资助 AI 项目",
        "韩国公共采购厅于 2026 年 12 月 7 日宣布，2027 年总支出预算最终确定为 3749 亿韩元，较 2026 年增长 26.1%。该计划将用于采购管理的新 AI 系统与先进技术产品示范应用相结合，使政府采购成为 AI 应用推广与供应商培育的一部分。",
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
        print("[fix] 定稿:", it.get("date"), it.get("time"), en)

    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(to, open(T_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(so, open(S_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("[fix] news.json 字段更新 %d 处 / 标题覆盖 +%d / 摘要覆盖 +%d"
          % (n_item, n_to, n_so))

    r = subprocess.run([sys.executable, os.path.join(BASE, "report.py")],
                       cwd=BASE, capture_output=True, text=True)
    print("[fix] 报告重生成 rc=%d | %s" % (r.returncode, (r.stdout or r.stderr).strip()[:300]))
    return 0 if r.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
