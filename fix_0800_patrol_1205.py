# -*- coding: utf-8 -*-
"""08:00 例行巡检：同步线上 3 条新资讯并人工定稿机翻硬伤。

背景：本地服务在 08:05 重启，且 MIT News AI 源本地静默，导致 07:00-08:00
窗口线上抓到的 3 条新条目未落到本地 data/news.json，报告比线上少 3 条。

本脚本：
1) 把线上 API 快照中的 3 条缺失条目合并进本地 data/news.json；
2) 对其中机翻硬伤做定点人工定稿（"编码船"、"Python Talk" 语序等）；
3) 同步写入两份 JSON 覆盖表，后续由 regen_overrides.py 固化为代码层。

注意：不做全量 retranslate.py —— 那会覆盖历史人工定稿译文。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0800patrol1205"

# 线上 /api/news 快照中本地缺失的 3 条（完整字段）
ONLINE_ITEMS = [
    {
        "id": "1187796f4433479d744d22e8534dcaa2",
        "source": "SiliconANGLE",
        "link": "https://siliconangle.com/2026/12/04/f5-to-acquire-ai-agent-security-specialist-zenity-for-700m/",
        "lang": "en",
        "date": "2026-12-05",
        "time": "07:46",
        "iso": "2026-12-05T07:46:31+08:00",
        "title": "F5 to acquire AI agent security specialist Zenity for $700M",
        "summary": "F5 Inc. is buying Zenity Ltd., a startup that helps enterprises prevent their artificial intelligence agents from misusing business data. The companies stated on Thursday that the deal is worth about $700 million. According to CTech, that’s a $200 million premium to Zenity’s last valuation.",
        "title_zh": "F5 将以 7 亿美元的价格收购 AI 智能体安全专家 Zenity。",
        "summary_zh": "F5 Inc. 正在收购 Zenity Ltd.，一个帮助企业防止其 AI 智能体滥用业务数据的初创公司。公司周四表示，该交易价值约为 7 亿美元。根据 CTech 的数据，这是 Zenity 最后估值的 2 亿美元溢价。",
        "translated": True,
        "method": "nllb",
    },
    {
        "id": "cb0c8bb2fd225ceec643113d37d5cc27",
        "source": "OpenAI",
        "link": "https://openai.com/business/customer-stories/sierra-internal-ai-codex",
        "lang": "en",
        "date": "2026-12-04",
        "time": "08:00",
        "iso": "2026-12-04T08:00:00+08:00",
        "title": "Sierra completes 3 months of work in 2 days with Codex",
        "summary": "Sierra uses Codex to build and scale an internal AI platform that helps employees find answers, prepare for meetings, ship code, and more.",
        "title_zh": "Sierra 在两天内完成了 3 个月的工作，用 Codex",
        "summary_zh": "西埃拉使用 Codex 来构建和扩展内部人工智能平台，帮助员工找到答案，准备会议，编码船，等等。",
        "translated": True,
        "method": "nllb",
    },
    {
        "id": "cb40fdfe4ad3dd3c8e11a0557e094feb",
        "source": "Simon Willison",
        "link": "https://simonwillison.net/2026/Dec/4/talk-python/",
        "lang": "en",
        "date": "2026-12-05",
        "time": "07:54",
        "iso": "2026-12-05T07:54:46+08:00",
        "title": "Talk Python: Hello Python 3.15, now we can use 3.11",
        "summary": "Talk Python: Hello Python 3.15, now we can use 3.11 I'm the guest on the latest episode of the Talk Python podcast with Michael Kennedy. We talked about a bunch of different topics - Datasette Lite and Datasette Agent , my post about why Python 3.15 means I can start using Python 3.11 , and plenty of other fun tangents. I got a plug in for the PSF annual fundraiser and the Call for Proposals for PyCon US 2027 (deadline is December 19th) at the end as well.",
        "title_zh": "Python Talk:Hello Python 3.15，现在我们可以使用 3.11。",
        "summary_zh": "问问 Python：你好 Python 3.15，现在我们可以使用 3.11 我与迈克尔·肯尼迪一起参加 Python Talk 播客的最新节目。我们谈到了很多不同的话题——Datasette Lite 和 Datasette Agent，我的文章关于 Python 3.15 的原因意味着我可以开始使用 Python 3.11，还有很多其他有趣的代码。我也收到了 PSF 年度筹款活动的插件，以及 PyCon US 2027（截止日期是 12 月 19 日）的提议召开。",
        "translated": True,
        "method": "nllb",
    },
]

# 人工定稿：英文原标题 -> (中文标题, 中文摘要)
FIX = {
    "F5 to acquire AI agent security specialist Zenity for $700M": (
        "F5 将以 7 亿美元收购 AI 智能体安全专家 Zenity",
        "F5 正在收购 Zenity——一家帮助企业防止其 AI 智能体滥用业务数据的初创公司。两家公司周四表示，这笔交易价值约 7 亿美元。据 CTech 报道，这比 Zenity 上一轮估值高出 2 亿美元。",
    ),
    "Sierra completes 3 months of work in 2 days with Codex": (
        "Sierra 借助 Codex 两天完成三个月的工作",
        "Sierra 使用 Codex 构建并扩展了一个内部 AI 平台，帮助员工查找答案、准备会议、交付代码等。",
    ),
    "Talk Python: Hello Python 3.15, now we can use 3.11": (
        "Talk Python 播客：你好 Python 3.15，现在我们能用 Python 3.11 了",
        "我作为嘉宾参加了与 Michael Kennedy 主持的最新一期 Talk Python 播客。我们聊了许多话题——Datasette Lite 和 Datasette Agent、我写的关于「为什么 Python 3.15 意味着我可以开始使用 Python 3.11」的文章，以及其他许多有趣的延伸话题。结尾我还顺便为 PSF 年度募捐活动和 PyCon US 2027 征稿（截止日期 12 月 19 日）做了宣传。",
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
    existing = {it["id"] for it in data["items"]}
    added = 0
    for src in ONLINE_ITEMS:
        if src["id"] not in existing:
            data["items"].append(dict(src))
            existing.add(src["id"])
            added += 1

    hits = 0
    for it in data["items"]:
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1

    # 保持按 ISO 时间倒序，与报告/网站「最新在前」一致
    data["items"].sort(key=lambda x: x.get("iso") or "", reverse=True)
    data["total_fetched"] = len(data["items"])
    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    print("[fix] 合并 %d/%d 条，定稿 %d/%d 条" % (added, len(ONLINE_ITEMS), hits, len(FIX)))
    print("[fix] 总条目 %d，覆盖表 标题 %d / 摘要 %d" % (len(data["items"]), len(t), len(s)))
    return 0 if added == len(ONLINE_ITEMS) and hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
