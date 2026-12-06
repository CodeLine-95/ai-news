# -*- coding: utf-8 -*-
"""07:00 例行巡检：人工定稿 07:00 整点抓取新增 3 条的 NLLB 机翻硬伤。

典型问题：
- 「Vibe-coding」误译为「微观编码」，且「a year after」被错置到句尾，
  语义变成「关闭构建器一年」；
- 「Tyro Taps Cognizant ...」标题整段未译，摘要中 merchant 在
  「商人/商务/商商」三种错译间摇摆，Tyro 被音译为「泰罗」；
- 「Memory Management」误译为「存储管理」（应为内存管理），
  摘要中「contiguous and paged allocation」等术语生硬直译。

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
STAMP = "0700patrol1207"

FIX = {
    "Vibe-coding startup Anything shuts down its AI app builder a year after reaching $100M valuation": (
        "Vibe 编程初创公司 Anything 在估值达到 1 亿美元一年后关停其 AI 应用构建器",
        "Anything 正建议其应用构建客户转向竞争对手 Replit。",
    ),
    "Tyro Taps Cognizant for Three-Year Merchant Data and AI Program": (
        "Tyro 选择 Cognizant 开展为期三年的商户数据与 AI 计划",
        "澳大利亚支付服务商 Tyro 已选择 Cognizant，开展为期三年的合作，整合其商户数据并开发面向商户服务的智能体 AI 工具。Cognizant 于 2026 年 12 月 6 日宣布该计划，目标是让超过 77,800 家 Tyro 商户更快完成入驻、获得更相关的报价并更快解决问题；系统集中化与具名 AI 能力仍属规划，而非已宣布完成。",
    ),
    "KV Cache Memory Management": (
        "KV 缓存内存管理",
        "本文分为五部分：估算缓存容量、连续与分页分配、在 vLLM 中配置 KV 缓存、采用写时复制的块分配器、回收、卸载与测量。对于一个全注意力解码器，若层数为 $L$、KV 头数为 $H_{KV}$、头维度为 $D$、保留 token 数为 $N$、每个缓存元素占 $b$ 字节，则 KV 缓存大小约为 $$ M_{KV}(N) = 2 L H_{KV} D N b。",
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
