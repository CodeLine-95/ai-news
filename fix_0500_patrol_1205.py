# -*- coding: utf-8 -*-
"""05:00 例行巡检：人工定稿本轮 3 条 NLLB 机翻硬伤 + 1 条历史坏覆盖表。

NLLB 对语义/专名的系统性误译，本轮典型问题：
- "Prioritizes Revenue Over User Growth" 译反为「优先考虑用户增长收入」
- "imploding"（内爆/崩盘）误译为「爆发」；"missed payrolls"（拖欠薪资）误译为「错过了薪水」
- "Pre-Storage"（存储前）误译为「预存档」
- 另修正一条历史条目覆盖表里本身的坏译文（"错过了薪水""崩"）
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
STAMP = "0500patrol1205"

FIX = {
    "OpenAI Memo Prioritizes Revenue Over User Growth Before Possible IPO": (
        "IPO 前备忘录：OpenAI 将营收置于用户增长之上",
        "CNBC 于 2026 年 12 月 4 日报道称，已看到 OpenAI 总裁 Greg Brockman 于 12 月 3 日发给员工的一份备忘录。Brockman 告诉员工要为成为上市公司所受的审视做好准备，并在公司筹备潜在首次公开募股之际，将营收而非每周用户增长作为公司的首要业务衡量指标。Brockman 写道：「我们应该迎难而上，承受与规范经营公司相关的压力，但要抵制那些阻碍使命的压力。」",
    ),
    "Robo-soldier startup imploding after co-founder firing, missed payrolls": (
        "联合创始人被解雇、拖欠薪资后，「机器人士兵」初创公司濒临崩盘",
        "资金枯竭导致一家人形机器人公司拖欠多期薪资，并在一名联合创始人要求 CEO 偿还一笔用于购置豪宅的公司贷款后将其解雇。这些事态表明，由埃里克·特朗普支持、声称正为现代战场研发「机器人士兵」的洛杉矶初创公司 Foundation Future Industries 正面临生存危机。据 CNBC 报道，该公司 CEO Sankaet Pathak 于 11 月 25 日解雇了联合创始人 Mike LeBlanc 及另外四名员工。匿名消息人士告诉 CNBC，LeBlanc 曾要求偿还并出具凭证，涉及 Pathak 于 2025 年为购置一处 460 万美元房产所动用的公司贷款。LeBlanc 随后于 12 月 3 日向洛杉矶高等法院提起不当解雇诉讼。据报道，他在诉状中称 Pathak 是一名「惯犯骗子」，就这笔贷款误导了投资者。",
    ),
    "Anthropic Adds Pre-Storage File Checks to Claude Enterprise": (
        "Anthropic 为 Claude Enterprise 新增存储前文件检查",
        "Anthropic 于 2026 年 12 月 4 日在 Claude Enterprise 的推理钩子（Inference hooks）中以测试版形式推出文件检查功能，使组织的安全端点能够在 Claude 存储某些 claude.ai 上传文件之前予以拒绝。该功能默认关闭。所有者需在「组织设置 → 数据与隐私 → 推理钩子」下启用「检查文件」，从而为安全团队提供一个针对选定上传文件的允许/拒绝决策点。",
    ),
    "Robo-soldier startup backed by Eric Trump misses payroll, may collapse": (
        "埃里克·特朗普支持的「机器人士兵」初创公司拖欠薪资，或将倒闭",
        "据报道，由美国总统唐纳德·特朗普之子埃里克·特朗普支持并为之提供建议的一家人形机器人公司已拖欠薪资，并可能因资金短缺而濒临倒闭。这家硅谷初创公司 Foundation Future Industries 声称正在研发和测试用于从乌克兰到加沙战场的机器人。匿名消息人士告诉 CNBC，该公司未能支付截至 10 月 30 日的当期员工薪资。员工们尤其愤怒，因为据称该公司联合创始人兼 CEO Sankaet Pathak 一年前动用了 460 万美元公司资金购置了一处俯瞰旧金山湾的豪宅。",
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
