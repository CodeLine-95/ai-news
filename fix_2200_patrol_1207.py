# -*- coding: utf-8 -*-
"""2026-12-07 22:00 例行巡检：补跑本轮新增 6 条 NLLB 机翻硬伤人工定稿。

修复重点：巴西投注→押注、培训→训练、密码姿势→密码态势、后数量加密→后量子密码学、
「QIZ Security Raises Series A」英文未译、Hoid 语序错乱等。
流程：回填 news.json + JSON 覆盖表，再经 scripts/regen_overrides.py 固化为代码层。
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "Brazil Bets on Building Its Own AI Capabilities":
        "巴西押注自建人工智能能力",
    "We Wanted Technology to Know Us Better, We Didn’t Think About How Much.":
        "我们本想让技术更懂我们，却没想过它会懂到这种程度",
    "QIZ Security Raises Series A to Scale AI Cryptographic Posture Management":
        "QIZ Security 完成 A 轮融资，规模化推进 AI 密码态势管理",
    "QIZ Security Reaches $36 Million in Funding to Help Enterprises Prepare for Post-Quantum Cryptography":
        "QIZ Security 累计融资达 3600 万美元，助企业应对后量子密码学",
    "Hoid Raises $7.8 Million to Automate AI Inference Tuning Across Chips":
        "Hoid 融资 780 万美元，自动化跨芯片 AI 推理调优",
    "QIZ Security raises $19 million Series A, promising better encryption in a time of cyber anxiety":
        "QIZ Security 完成 1900 万美元 A 轮融资，承诺在网络安全焦虑时代提供更佳加密",
}

SUMMARY_FIX = {
    "Brazil Bets on Building Its Own AI Capabilities":
        "巴西宣布将投资 23 亿雷亚尔（约合 4.1 亿美元）用于两个项目以扩大计算能力，目标是训练和运行本国自己的 AI 系统。在 AI 算力方面，巴西是拉丁美洲的领导者。这些投资进一步巩固了巴西在该地区的地位，但拉美在这一领域仍落后于世界其他地区。根据联合国拉丁美洲和加勒比经济委员会与智利国家人工智能中心（CENIA）近期发布的研究，即便在这些新项目之前，巴西也已占据拉美和加勒比地区 92% 的算力。",
    "We Wanted Technology to Know Us Better, We Didn’t Think About How Much.":
        "随着人工智能越来越深入地嵌入企业运营，围绕隐私的讨论正在发生变化。它不再仅限于系统能访问哪些信息。我们还必须追问：系统能从这些信息中推断出什么、能影响哪些决策、以及被授权采取哪些行动。试想一个接入组织内部知识库、客户记录、支持平台与运营工具的 AI 智能体。",
    "QIZ Security Raises Series A to Scale AI Cryptographic Posture Management":
        "QIZ Security 于 2026 年 12 月 7 日宣布，由 Team8 领投的 A 轮融资使公司累计融资额达到 3600 万美元。资金将用于扩充工程与研究团队、增加安全生态整合，并推动其密码态势管理平台的市场增长——该平台利用 AI 盘点并修复密码学风险。",
    "QIZ Security Reaches $36 Million in Funding to Help Enterprises Prepare for Post-Quantum Cryptography":
        "由 Team8 领投的 A 轮融资支持一款软件，帮助企业在迁移到后量子标准之前梳理证书、密钥与算法。",
    "Hoid Raises $7.8 Million to Automate AI Inference Tuning Across Chips":
        "Hoid 的 780 万美元种子轮融资支持一款编译器，该编译器针对 NVIDIA 与 AMD 芯片上的 AI 推理进行硬件特定改动的基准测试。",
    "QIZ Security raises $19 million Series A, promising better encryption in a time of cyber anxiety":
        "QIZ Security 正聚焦在线安全中一个无处不在却常被忽视的环节：加密。",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("定稿并回填条目:", applied)

    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")], check=True)


if __name__ == "__main__":
    main()
