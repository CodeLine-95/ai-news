# -*- coding: utf-8 -*-
"""11:00 例行巡检：对本轮整点抓取新增的 2 条资讯做定点人工定稿。

NLLB 机翻硬伤：
  1) "OpenAI Reports Six Manuscripts Disprove 4D Smooth Poincaré Conjecture"
     - Poincaré 被译成「指针」（应为数学家「庞加莱」）；
     - Khovanov homology 被译成「霍瓦诺夫同学」（应为「霍瓦诺夫同调」）；
     - nonabelian monopoles 被译成「非贝利断」（应为「非阿贝尔单极子」）；
     - families 在数学语境被译成「家庭」（应为「族」）。
  2) "House Panels Release Jensen Huang Transcript on Chip Diversion"
     - House Panels 被译成「众议院面板」（应为「众议院委员会」）；
     - transcript 被译成「转变版」（应为「笔录/文字记录」）；
     - Select Committee on the CCP 被译成「中共委员会」（应为「众议院中共问题特别委员会」）；
     - Jensen Huang 应保留通用译名「黄仁勋」。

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
STAMP = "1100patrol1205"

FIX = {
    "OpenAI Reports Six Manuscripts Disprove 4D Smooth Poincaré Conjecture": (
        "OpenAI 报告六份手稿驳斥四维光滑庞加莱猜想",
        "2026 年 12 月 5 日，OpenAI 在其公开数学库中加入六份手稿及配套的 Lean 形式化证明，提出两种独立方法，称其驳斥了四维光滑庞加莱猜想，并解决了奇异四球、光滑打结、山边（Yamabe）不变量与连通和等问题。发布历史将该包标注为 2026 年 12 月 4 日版，归入结果族 381。此次更新将目录从 375 个族中的 730 份手稿扩充至 376 个族中的 736 份，其中一种方法使用霍瓦诺夫同调（Khovanov homology），另一种使用非阿贝尔单极子。",
    ),
    "House Panels Release Jensen Huang Transcript on Chip Diversion": (
        "众议院委员会公布黄仁勋关于芯片转移的问询笔录",
        "众议院外交事务委员会主席布莱恩·马斯特（Brian Mast）与众议院中共问题特别委员会主席约翰·穆尔纳尔（John Moolenaar）于 2026 年 12 月 4 日公布了 NVIDIA 首席执行官黄仁勋（Jensen Huang）2026 年 12 月 1 日宣誓接受问询的完整笔录，披露了他何时意识到 AI 芯片被转移至中国的新证据。",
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
