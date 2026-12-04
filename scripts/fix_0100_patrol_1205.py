# -*- coding: utf-8 -*-
"""01:00 例行巡检：人工定稿 7 条 NLLB 误译条目。

本轮 01:00 前后抓取新增 7 条，NLLB 已完成翻译，但存在术语与专名误译：
Gradient Amplification→「渐进式扩大」、rationale warmups→「理性变暖」、
Crashtral→「崩模拟」、Interview Series→「面试系列」、
continuous batching→「连续批量」、per-user monthly platform fee→「月薪平台费用」等。
全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：基于英文原文重写标题与摘要。

定稿写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0100patrol1205"

FIX = {
    "OpenAI Announces ChatGPT Enterprise Discounts for California Agencies": {
        "title_zh": "OpenAI 宣布为加州政府机构提供 ChatGPT 企业版折扣",
        "summary_zh": (
            "OpenAI 于 2026 年 12 月 4 日宣布，符合条件的加州州与地方政府机构可通过全州协议"
            "获得 ChatGPT Enterprise：免收每位用户的每月平台费，符合条件的按量使用费用享"
            " 5 折优惠，且没有最低席位数或支出承诺。预期用途包括审阅复杂文件、管理预算与"
            "减少日常行政事务。"
        ),
    },
    "Google Research Uses Gradient Amplification to Skip Rationale Warmups": {
        "title_zh": "Google Research 用梯度放大跳过推理依据预热",
        "summary_zh": (
            "Google Research 于 2026 年 12 月 4 日推出承诺度调优（commitment tuning）。"
            "这项后训练方法可直接从问答对训练推理模型，无需标注推理依据；其梯度放大强化学习"
            "算法在三个文本基准上，于足够高的承诺度下摆脱了「冷启动」——而在无提示的强化学习"
            "设置中，这些基准的得分为零。"
        ),
    },
    "Siadhal Magos, Co-Founder and CEO of Metaview – Interview Series": {
        "title_zh": "Metaview 联合创始人兼 CEO Siadhal Magos 访谈",
        "summary_zh": (
            "Siadhal Magos 是 AI 招聘公司 Metaview 的联合创始人兼首席执行官，该公司由他与"
            " Shahriar Tajbakhsh 于 2018 年创立。创办 Metaview 前，他曾在 Betfair、Tesco、"
            "Osper 和 Uber 担任产品职务，专注于司机支付。看到招聘决策往往依赖碎片化的面试"
            "反馈后，他着手开发工具，帮助组织从招聘对话与招聘历史中学习。"
        ),
    },
    "Mistral AI Releases Crashtral, a 1.5B Crash Simulation Foundation Model": {
        "title_zh": "Mistral AI 发布 15 亿参数碰撞模拟基础模型 Crashtral",
        "summary_zh": (
            "Mistral AI 发布了 Mistral Crash Dynamics（又称 Crashtral）——可预测整车在正面"
            "碰撞中如何变形的碰撞模拟基础模型。这是 Mistral 首个物理学基础模型，也是 Forged"
            " 家族的最新成员，与 Timestral、Clipstral 并列。研究团队表明，一个在多种车型上"
            "训练的模型可胜过各自的专用模型。对 CAE 团队而言，关键在于数据：微调所需的昂贵"
            "求解器运行次数远少于从头训练。速览：参数规模 15 亿（L 版），另有 S 版（2900 万）"
            "与 M 版（3.58 亿）；预训练输入网格约 70 万至 270 万节点；运行于 NVIDIA 数据中心"
            " GPU——单张 H200 可在 3000 万节点网格上训练 M 版模型，2000 万节点网格单帧在单张"
            " H200 上耗时 9 秒；量化版本未披露。"
        ),
    },
    "Rishabh Pande, ML and AI Researcher – Interview Series": {
        "title_zh": "机器学习与 AI 研究员 Rishabh Pande 访谈",
        "summary_zh": (
            "Rishabh Pande 是机器学习与 AI 研究员，研究重点是欺诈检测、身份验证以及欺诈模型"
            "在生产环境中的表现。他以个人身份接受 Unite.AI 采访，讨论了欺诈系统如何区分合法"
            "的 AI 购物智能体与恶意自动化，以及身份与委托授权如何帮助界定智能体被允许执行的"
            "操作。"
        ),
    },
    "Continuous Batching and Scheduling: An Introduction": {
        "title_zh": "连续批处理与调度：入门介绍",
        "summary_zh": (
            "本文概述分为三部分：从静态批处理到连续批处理、迭代级调度器、Token 预算与预填充"
            "策略。静态批处理会在执行前将请求分组，并让整组请求一直共同等待，直到全部完成。"
        ),
    },
    "Expanding AI access for California’s public servants": {
        "title_zh": "扩大加州公务员对 AI 的使用范围",
        "summary_zh": (
            "符合条件的加州州与地方机构可获得 ChatGPT Enterprise：免收每位用户的每月平台费，"
            "使用费用享 5 折优惠。了解如何申请报价。"
        ),
    },
}


def backup(path):
    shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
