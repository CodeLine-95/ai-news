# -*- coding: utf-8 -*-
"""07:00 例行巡检：人工定稿本轮 3 条 NLLB 机翻硬伤。

本轮典型问题（均为 NLLB-200 对专名的系统性误译）：
- "AWS re:Invent takeaways: Provable security could unlock enterprise agents"
  "Provable"（可证明）误译为「可测试」，摘要语句不通。
- "TSMC Announces New Arizona Investment at Fab 5 Groundbreaking"
  "groundbreaking"（破土动工）被音译成「尼克斯仪式」，"900-acre"（900 英亩）
  被截成「900 英的」。
- "TSMC adds $100B to Arizona factory because everyone is thirsty for chips"
  专名 "TSMC"（台积电）被音译成「美国特斯马公司 / 美国智能化工公司」，严重失实。

人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0700patrol1205"

FIX = {
    "AWS re:Invent takeaways: Provable security could unlock enterprise agents": (
        "AWS re:Invent 要点：可证明的安全性或可解锁企业智能体",
        "今年 AWS re:Invent 最鲜明的要点之一：智能体已取代人类开发者，成为云中最重要的新客户。不过，企业只有在能够证明智能体仍处于掌控之下时，才会放手让它们投入使用。",
    ),
    "TSMC Announces New Arizona Investment at Fab 5 Groundbreaking": (
        "台积电在 Fab 5 开工仪式上宣布新的亚利桑那州投资",
        "据白宫发布的仪式官方网络直播，台积电董事长兼首席执行官魏哲家（C.C. Wei）于 2026 年 12 月 4 日在凤凰城举行的仪式上宣布，再向亚利桑那州投资 1000 亿美元，标志着 Fab 5 半导体工厂破土动工以及占地 900 英亩的南园区启动。美国总统唐纳德·特朗普表示，这一承诺将台积电计划在亚利桑那州的投资从 2650 亿美元提高到 3650 亿美元。",
    ),
    "TSMC adds $100B to Arizona factory because everyone is thirsty for chips": (
        "芯片需求旺盛，台积电再向亚利桑那州工厂追加 1000 亿美元",
        "想要芯片？台积电将向其位于亚利桑那州的新芯片工厂再投入 1000 亿美元。",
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
    for it in data.get("items", []):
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

    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
