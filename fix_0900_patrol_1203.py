# -*- coding: utf-8 -*-
"""09:00 例行巡检：人工定稿本轮新增 4 条的机翻硬伤。

NLLB 对专有名词与领域词存在系统性误译，本轮典型问题：
  - Automattic→「自动化公司」、Miles→「英里」（公司名/产品名被意译）
  - Andy Peatling→「安迪皮特林」（人名音译丢失原文）
  - Grok Build→「Grok 建设」（产品名被意译）
  - Telegram→「电报」（公司名被意译）、Dictator→「独裁者」（产品名被意译）
  - Leave a Nest→「离开巢」（公司名被意译）、dot→「点」（产品名被意译）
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
STAMP = "0900patrol1203"
TZ = timezone(timedelta(hours=8))

# 键为英文标题的唯一前缀（规避弯引号等字符差异），值为 (中文标题, 中文摘要)
FIX_BY_PREFIX = {
    "Automattic Buys Miles": (
        "Automattic 收购 Miles，为 WordPress 增加 AI 设计智能体",
        "Automattic 于 2026 年 12 月 2 日宣布收购 Miles——一款专为设计、重新设计 WordPress 网站而打造的 AI 智能体。"
        "Miles 创始人 Andy Peatling 将重返公司，这笔交易为 Automattic 现有的网站构建 AI 工具增添了专注设计的产品。"
        "该智能体是为开源 WordPress 项目开发的。",
    ),
    "OpenAI Reaches SpaceX": (
        "OpenAI 与 SpaceX 达成协议，模型继续在 Grok Build 中提供",
        "OpenAI 于 2026 年 12 月 2 日宣布与 SpaceX 达成新协议，使 OpenAI 模型继续在 Grok Build（此前名为 Cursor 的编程产品）中可用，"
        "并让更多开发者与企业能够使用 Astra 模型。该协议取代了 OpenAI 逐步终止 Cursor 模型合同、不再提供未来模型的计划。"
        "Grok Build 在 X 上的一篇帖子中表示，OpenAI 模型现已可用，包括其所称的完整 GPT-6 家族（命名为 Astra 和 Sol 6.2），"
        "同时继续支持各类第三方模型。",
    ),
    "Telegram Debuts Dictator": (
        "Telegram 推出 Mac 版 Dictator 与算法新闻流",
        "活动主办方透露，Telegram 创始人 Pavel Durov 于 2026 年 12 月 2 日在迪拜 Blockchain Life 2026 大会上"
        "发布了 macOS AI 智能体 Dictator，以及算法驱动的新闻信息流（News Feed）。他还推出面向机器人与迷你应用（Mini Apps）的免费 Serverless 托管，"
        "并带来包括支持 100 多种语言翻译在内的 AI 消息功能。",
    ),
    "How Leave a Nest": (
        "Leave a Nest 首席信息官如何用 dot 发现一张过时的幻灯片",
        "在一场研讨会的前一天，George Yoshida 的 dot 发现了一张过时的幻灯片。"
        "这位 Leave a Nest 的首席信息官分享了 dot 如何帮助他处理 Slack 中的 IT 请求。",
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
