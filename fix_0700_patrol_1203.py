# -*- coding: utf-8 -*-
"""07:00 例行巡检：人工定稿本轮新增条目的机翻硬伤并写入覆盖表。

NLLB 对专有名词与领域词存在系统性硬伤，本轮（2026-12-03 07:00 抓取）
典型问题：BonusX→斯 X、incident command→现象指挥、bridge-call→旧桥接模式、
price of entry→入口价格、data harmonization→数据协调（语境应为数据协调/数据一致性）。
人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0700patrol1203"
TZ = timezone(timedelta(hours=8))

# 键为英文标题的唯一前缀（规避弯引号等字符差异），值为 (中文标题, 中文摘要)
FIX_BY_PREFIX = {
    "Shrinking platform teams swap million-alert days": (
        "平台团队人越减越少：用「几分钟定位根因」取代「每天数百万条告警」",
        "云资产规模增长快于运维团队扩张，沿用多年的事故指挥「电话桥会」模式开始失灵。"
        "AI 站点可靠性工程（SRE）智能体正试图成为应急响应中的第一顺位主角。",
    ),
    "AI shopping agents push retailers to rethink": (
        "AI 购物智能体倒逼零售商重做数据底座",
        "随着 AI 智能体开始替消费者购物，数据协调（data harmonization）正成为零售商的入场门槛。"
        "原本为人类购物者打造的系统必须开始服务智能体，而智能体商务正在改写这些系统的要求。"
        "一次购买决策，可能取决于分散在多个系统中的商品、价格、库存和配送信息。",
    ),
    "BonusX relies on graphs and AI": (
        "BonusX 用图谱与 AI 帮用户发现公共福利、穿越官僚流程",
        "「简单」与「官僚程序」很少同时出现，但意大利的一款个人助理正是为了简化公共福利的获取而设计。"
        "BonusX 开发了一个平台，帮助人们发现自己有资格享受的税务与福利，并从头到尾管理申请流程。",
    ),
    "AI agents are rewriting the rules of enterprise data": (
        "AI 智能体正在改写企业数据规则，戴尔调整基础设施应对",
        "AI 智能体正在改变企业访问、管理与保护数据的方式，暴露出为传统应用构建的存储基础设施的局限。"
        "当企业走出 AI 试验阶段，挑战已不再是简单地提供数据，而是确保智能体在不牺牲安全性、"
        "也无需付出高昂数据搬迁成本的前提下，拿到正确的信息。",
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
    matched_prefixes = set()
    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for it in data.get("items", []):
        title = it.get("title") or ""
        for prefix, (zh_t, zh_s) in FIX_BY_PREFIX.items():
            if title.startswith(prefix):
                it["title_zh"] = zh_t
                it["summary_zh"] = zh_s
                it["translated"] = True
                it["method"] = "manual"
                t[title] = zh_t
                s[title] = zh_s
                hits += 1
                matched_prefixes.add(prefix)
                break

    now = datetime.now(TZ).replace(second=0, microsecond=0)
    nxt = now.replace(minute=0) + timedelta(hours=1)
    data["last_update"] = now.isoformat()
    data["next_update"] = nxt.isoformat()

    save(DATA, data)
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    missing = set(FIX_BY_PREFIX) - matched_prefixes
    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX_BY_PREFIX)))
    if missing:
        print("[fix] 未命中前缀:", missing)
    print("[fix] last_update=%s next_update=%s" % (data["last_update"], data["next_update"]))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX_BY_PREFIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
