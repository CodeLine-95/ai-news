# -*- coding: utf-8 -*-
"""2026-12-01 16:00 例行巡检：定稿本轮沙箱恢复后首轮抓取新增的 10 条 NLLB 机翻缺陷。

典型问题：StepFun→「步」、Visium→「视团」、General Catalyst→「通用催化器」、
XPENG→保留英文却被译成「发电」、Amazon Web Services→「亚马逊网页服务」等专有名词
被按普通词翻译，另有标题语义颠倒与摘要中英混杂。沿用既有策略：人工定稿写入
data JSON + data 覆盖表 + 代码层覆盖表 + 报告。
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
    "FBI Launches Countershift to Defend Against Automated Intrusions": (
        "美国联邦调查局推出 Countershift 计划，抵御自动化入侵",
        "美国联邦调查局于 2026 年 11 月 30 日启动 Countershift 计划，这是一项为期 90 天的"
        "全国网络防御与韧性行动，围绕威胁态势的六大转变展开。此前 FBI 曾警告称，"
        "部分自动化入侵从最初锁定目标到获得特权访问仅需不到三小时。",
    ),
    "LG Electronics Previews Bipedal CLOiD Ahead of CES 2027 Press Event": (
        "LG 电子在 CES 2027 发布会前预览双足行走的 CLOiD 机器人",
        "LG 电子于 2026 年 12 月 1 日发布 CES 2027 新闻发布会邀请函，称其中首次公开了"
        "公司 CLOiD 人形机器人双足站立的照片。LG World Premiere 活动定于 2027 年 1 月 5 日"
        "在拉斯维加斯举行。邀请函画面中，CLOiD 正步入客户的生活空间。",
    ),
    "StepFun Releases Step 5 and Reports Higher Scores With Fewer Tokens": (
        "阶跃星辰发布 Step 5，称以更少 token 取得更高分数",
        "阶跃星辰（StepFun）于 2026 年 11 月 30 日发布 Step 5，升级其面向智能体任务的旗舰模型，"
        "并通过 StepFun API 开放使用。公司称该模型在 Artificial Analysis 智能指数上得分 40，"
        "高于 Step 5 Preview 的 29 分，同时每项任务的输出 token 减少 53%。"
        "此前的 Step 5 Preview 采用稀疏混合专家架构，每 token 激活 6000 亿总参数中的 270 亿。",
    ),
    "At re:Invent, AWS accelerates agentic coding with mathematical bug-hunting tools and self-learning agents": (
        "在 re:Invent 上，AWS 借助数学化查错工具与自学习智能体加速智能体编程",
        "AI 智能体在短时间内取得了长足进步，但亚马逊云科技（AWS）认为仍有改进空间。",
    ),
    "AWS Gives Coding Agents Shared Memory and Concurrency Bug Checks": (
        "AWS 为编程智能体带来共享内存与并发缺陷检查",
        "亚马逊云科技在 2026 年 11 月 30 日的 re:Invent 开发者主题演讲上宣布，"
        "重建 AWS Amplify 并推出面向团队的共享版 Kiro Crew。公司还提供了 Project C2 的"
        "受控预览访问，该项目将 AI 智能体与自动推理结合，用于发现并发缺陷。",
    ),
    "Meet Claude-BugHunter: An Open-Source Bug Bounty Skill Bundle for Claude Code": (
        "认识 Claude-BugHunter：面向 Claude Code 的开源漏洞赏金技能包",
        "印度网络安全工程师 Sachin Sharma（ElementalSoul）开源了 Claude-BugHunter，"
        "这是一个用于漏洞赏金和外部红队工作的 Claude Code 技能包。2.1.0 版本包含 85 个技能和 "
        "16 个斜杠命令。其核心 hunt-* 技能提炼自 24 类漏洞的 681 份公开报告模式。"
        "它用按主题触发的技能、范围检查和验证关卡，取代了单一的庞大「安全提示词」。"
        "可通过 GPULeaderboard.com 的 Chrome 扩展查看部署选项和规格。要点：包含 85 个技能、"
        "16 个斜杠命令、58 个 hunt-* 技能、681 份报告模式（433 份单独引用）；可运行于任何装有 "
        "Claude Code、OpenCode、Codex CLI、Hermes Agent 或 Google AntiGravity 的笔记本电脑；"
        "cbh CLI 需要 Python 3.9+；Burp Suite 与 Docker 为可选项。",
    ),
    "XPENG Says Turing AI Chips Now Power Its Entire Vehicle Lineup": (
        "小鹏汽车称图灵 AI 芯片已搭载其全部在售车型",
        "据 CNBC 2026 年 12 月 1 日报道，小鹏汽车总裁顾宏地表示，公司目前销售的每一款车型"
        "都采用其自研的图灵 AI 芯片。这家中国车企正考虑向汽车和机器人公司供应芯片、AI 模型及"
        "自动驾驶技术。相关言论出自 2026 年 11 月 13 日的一次采访，并随该报道一并发布。",
    ),
    "Visium Raises $9M to Scale Agentic AI for Biopharma and Specialty Chemicals": (
        "Visium 融资 900 万美元，扩大面向生物制药与特种化学品的智能体 AI",
        "Visium 完成首轮机构融资，筹集 900 万美元，用于拓展将智能体 AI 引入生命科学与"
        "特种化学品领域的工作。这家瑞士公司表示，在历经八年自力更生后，其年化收入运行率"
        "已达到 2000 万美元，业务模式是围绕在科研企业既有系统中部署 AI 展开。"
        "该轮融资于今年早些时候完成，由 Columbus Venture Partners 与 Concentric 共同领投。",
    ),
    "After 8 years bootstrapped, Visium bags $9M to scale its sovereign biopharma AI agents": (
        "八年自力更生后，Visium 获 900 万美元融资以扩展其自主生物制药 AI 智能体",
        "瑞士 AI 初创公司 Visium SA 花了近八年时间，向部分客户展示 AI 如何改变实验室工作。"
        "如今，在首次引入外部融资后，它计划在更大的舞台上展示自己的实力。",
    ),
    "AI rollup startup Aries Global lands $500M in non-dilutive funding from General Catalyst": (
        "AI 整合型初创公司 Aries Global 获 General Catalyst 5 亿美元非稀释性融资",
        "Aries 收购成熟软件公司并用 AI 对其进行改造，计划利用这笔新资金推进规模更大的交易。",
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

    print("[fix_1600_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
