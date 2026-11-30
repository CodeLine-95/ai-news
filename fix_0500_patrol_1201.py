# -*- coding: utf-8 -*-
"""2026-12-01 05:00 例行巡检：定稿 05:00 整点抓取新增的 6 条 NLLB 机翻缺陷。

问题包括：品牌误译（Nielsen DoubleVerify→双核实、Amazon Quick→快文件/快表、
SpaceXSI→SpaceXAI）、措辞硬伤（takes another shot→再次打击、survey→重新塑造、
College Board→大学委员会/学院委员会不一致）等。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，
并重新生成摘要报告，使报告与网站数据一致。
"""
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "How agents are reshaping software engineering": (
        "智能体如何重塑软件工程",
        "Google Antigravity 负责人 Varun Mohan 分享自主智能体与 Gemini 4 如何重塑日常软件工程。",
    ),
    "The College Board says SAT test taker data was breached with help from AI": (
        "美国大学理事会称 SAT 考生数据在 AI 协助下遭泄露",
        "美国大学理事会（College Board）称发生数据泄露，暴露了与 SAT 和 AP（大学预修课程）考试相关的学生及专业人员的姓名与电子邮箱地址，此前由 NPR 报道。理事会在博客文章中表示，攻击者可能使用「复杂的 AI 工具」访问用于创建账户和申请助学的系统。理事会称「没有证据表明有人不当访问我们的考试成绩和内容库」，并补充说攻击者在某些情况下可能提交了密码重置请求。",
    ),
    "AWS re:Invent 2026: The cloud desktop becomes the control point for AI agents": (
        "AWS re:Invent 2026：云桌面成为 AI 智能体的控制中枢",
        "本周，亚马逊云科技（AWS）2026 年度 re:Invent 大会在拉斯维加斯举行。用亚马逊自己的话说，AI 智能体「处于一切的中心」。与去年相比，围绕 AI 的讨论已经改变——问题不再是智能体能否完成真正的工作。",
    ),
    "SpaceXSI Unifies Cursor and Grok Build Around a New Agents Window": (
        "SpaceXSI 以全新 Agents Window 整合 Cursor 与 Grok Build",
        "SpaceXSI 于 2026 年 11 月 30 日表示，Cursor 正在成为 Grok Build 桌面应用，其重写的 Agents Window 响应速度提升三倍。现有的 Grok Build TUI 将成为桌面应用的配套终端产品，运行改进版的 Cursor 智能体框架。核心体验保持不变：IDE、现有智能体会话和第三方模型继续照常工作。",
    ),
    "Nielsen Closes DoubleVerify Deal to Support Agentic AI Advertising": (
        "尼尔森完成收购 DoubleVerify，以支持智能体 AI 广告",
        "尼尔森于 2026 年 11 月 30 日表示，已完成对 DoubleVerify 的收购，为合并生效前持有的每股 DV 普通股支付 13.60 美元现金。DoubleVerify 成为尼尔森旗下的私营企业，其股票不再公开交易，并将继续以 DV 名称和品牌运营。2026 年 8 月 6 日宣布的最终协议对 DoubleVerify 的企业价值估值约为 21.5 亿美元。",
    ),
    "Amazon takes another shot at productivity software, this time with AI agents": (
        "亚马逊再度进军效率软件，这次主打 AI 智能体",
        "亚马逊宣布面向企业推出自有文字处理、电子表格和幻灯片演示应用。Quick Docs、Quick Sheets 和 Quick Slides 属于 AWS Quick——一款 2025 年 10 月推出的企业 AI 助手，包含 AI 智能体、工作流自动化和生成式 AI 聊天机器人。与其他面向企业的效率套件一样，新的云端应用包含辅助用户的 AI 智能体。不过，亚马逊的应用似乎更强调那些依赖 AI 智能体处理核心任务、主动进行修改的用户。亚马逊公告称：「智能体可以让数据保持最新、留下评论或作出回复，并进行带追踪的编辑。Quick 有自己的光标，员工可以看到智能体在任意时刻的工作位置。」",
    ),
}


def put_override(path, key, value):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    d[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def upsert_py_dict(src, dict_name, mapping):
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        pat = re.compile(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", re.M)
        body = pat.sub("", body)
    additions = ""
    for en, zh in mapping.items():
        additions += "\n    %r: %r," % (en, zh)
    return src[:start] + body.rstrip("\n") + additions + "\n" + src[end:]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    n = 0
    for it in data.get("items", []):
        t = it.get("title")
        if t in FIXES:
            zh_t, zh_s = FIXES[t]
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            n += 1

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES",
                             {en: zh_t for en, (zh_t, _) in FIXES.items()})
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES",
                             {en: zh_s for en, (_, zh_s) in FIXES.items()})
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    import report
    report.main()

    print("[fix_0500_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
