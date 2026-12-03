# -*- coding: utf-8 -*-
"""19:00 例行巡检：人工定稿本轮 19:00 抓取的 5 条新增条目。

NLLB 专名误译：
  - Anthropic 被意译成「人类」（标题开头 + 联合声明公司名单）
  - Embodied AI 被直译成「体现的 AI」（应为「具身智能」）
  - 另有 NSA/CISA/ONCD 摘要语义不顺，一并定稿。

定稿写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "1900patrol1203"

FIX = {
    "NSA, CISA, and ONCD warn of AI risks to current encryption systems": {
        "title_zh": "NSA、CISA 与 ONCD 警告：AI 对现行加密系统构成风险",
        "summary_zh": (
            "美国国家安全局（NSA）、网络安全与基础设施安全局（CISA）与国家网络总监办公室"
            "（ONCD）警告称，AI 模型对现行加密体系构成新的风险；美国企业报告其最新系统"
            "已能破解支撑密码学的复杂数学难题。这些机构表示目前尚无迫近的威胁，但正推动"
            "尽快转向后量子密码学，并指出对手已经在收集加密数据、留待日后解密。"
        ),
    },
    "Galbot Brings Embodied AI Robots to Table Tennis World Cup": {
        "title_zh": "Galbot 携具身智能机器人亮相乒乓球世界杯",
        "summary_zh": (
            "2026 年 12 月 2 日，Galbot 与国际乒乓球联合会（ITTF）在成都举行的 ITTF "
            "混合团体世界杯上达成合作，成为 ITTF 世界杯官方合作伙伴。该协议旨在让 Galbot "
            "的机器人走出赛事演示，进入实际服务与新型互动玩法。"
        ),
    },
    "Anthropic, OpenAI, and others push for urgent upgrade to advanced encryption": {
        "title_zh": "Anthropic、OpenAI 等公司敦促紧急升级高级加密",
        "summary_zh": (
            "由美国科技巨头组成的联盟呼吁各组织在系统中迅速采用高级加密标准，支持美国政府"
            "针对 AI 带来的不断演变威胁而加强保护的指导方针。这份由 Amazon、Anthropic、"
            "Apple、Cloudflare、Google、Microsoft、OpenAI 与 Oracle 联合发布的声明，"
            "紧随美国国家安全局（NSA）的警告——NSA 提及未公开的「近期发现」对目前用于"
            "保护敏感数据与基础设施的加密系统构成「重大威胁」。"
        ),
    },
    "Writing a PRD for an AI Feature: The Sections You Need When the Product Is Wrong by Design": {
        "title_zh": "为 AI 功能撰写 PRD：当产品天生就可能出错时，你需要写哪些章节",
        "summary_zh": (
            "标准的 PRD（产品需求文档）描述系统要做什么。而对 AI 功能，你还必须定义它"
            "多久会出错一次、以哪些方式出错，以及出错后会发生什么。下面是一份可直接复制的"
            " 12 节模板。如果 AI 功能的 PRD 没有写明可接受的错误率，这个功能最终仍然会有"
            "一个错误率——只是没人提前定义它。"
        ),
    },
    "Anthropic Publishes Eight-Company Call for Post-Quantum Migration": {
        "title_zh": "Anthropic 发布八家公司联合声明，呼吁向后量子密码迁移",
        "summary_zh": (
            "2026 年 12 月 2 日，Amazon、Anthropic、Apple、Cloudflare、Google、Microsoft、"
            "OpenAI 与 Oracle 发布联合声明，支持美国政府敦促各组织加快迁移至美国国家标准与"
            "技术研究院（NIST）后量子密码标准中算法的指导方针。这些公司表示，正协助各组织"
            "与政府在整个互联网上落实这一转变。该声明与美方的一项表态相伴发布。"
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新")
    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
