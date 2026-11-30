# -*- coding: utf-8 -*-
"""2026-12-01 04:00 例行巡检：定稿本轮 03 点调度新增 7 条 NLLB 机翻硬伤。

问题包括：品牌误译（Anthropic→人类、Google Research→Google 研究公司）、
术语错译（superintelligence→超级情报、lattice-based→基于的、Falcon→猎、
threshold→门、grid→电网、checkpoints→检查站）以及语义崩坏。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
"""
import json
import os
import re

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "Google Research Details GenFocal for Local Climate Risk Assessment": (
        "Google Research 详解 GenFocal：面向本地气候风险评估的降尺度框架",
        "Google Research 于 2026 年 11 月 30 日发布 GenFocal——一个开源机器学习框架，"
        "可将约 150 公里网格上的每日气候模拟降尺度为约 25 公里、每两小时采样的区域天气数据，"
        "同时公开代码、训练检查点、评估资源与降尺度集合结果。",
    ),
    "OpenAI would rather have no superintelligence than one that takes control from humanity": (
        "OpenAI：宁可没有超级智能，也不要一个从人类手中夺走控制权的超级智能",
        "OpenAI 呼吁为超级智能研发制定共同标准，提出可调节的能力上限，以及在跨越特定阈值前提供安全证明。"
        "Sam Altman、Greg Brockman 与 OpenAI 表示，他们宁愿放弃超级智能，"
        "也不愿「以一种让人类丧失掌控自身未来能力的方式去构建它」。",
    ),
    "OpenAI Proposes Shared Limits on Superintelligence Development": (
        "OpenAI 提议为超级智能研发设定共同限制",
        "OpenAI、Sam Altman 与 Greg Brockman 于 2026 年 11 月 30 日提出超级智能的共同标准："
        "限制其能力相对于人类的比例，并要求开发者在跨越 successive 能力阈值前证明安全防护措施。"
        "首要原则允许这些限制随着安全、安保与对齐方法的信心增强以及人类能力提升而逐步演进。",
    ),
    "Anthropic reportedly used Claude to find a potential flaw in encryption meant to withstand future quantum computers": (
        "据报道 Anthropic 用 Claude 发现后量子加密的潜在漏洞",
        "密码学研究者 Nadim Kobeissi 表示，Anthropic 的 Claude 发现了基于格的后量子加密中的一处漏洞，"
        "影响 ML-KEM、Falcon 与 ML-DSA 等算法。目前该结果仅与量子计算机场景相关。",
    ),
    "Anthropic Plans Disclosure on Post-Quantum Encryption Security": (
        "Anthropic 计划披露后量子加密安全性相关进展",
        "路透社于 2026 年 11 月 30 日援引三名知情人士报道，Anthropic 计划就后量子加密的安全性发布一项公告。"
        "消息人士称正式公告可能于当天稍晚发布；因未获授权披露信息，这些人要求匿名。",
    ),
    "Salesforce Brings Seller Workflows to AWS Quick with Beta Plugin": (
        "Salesforce 通过 Beta 插件将卖家工作流带入 AWS Quick",
        "Salesforce 与 Amazon Web Services 于 2026 年 11 月 30 日宣布推出 AWS Quick 的 Salesforce Beta 插件，"
        "把客户数据与销售动作纳入卖家工作流。此次 re:Invent 公告还包括正式可用的 Tableau 与 Informatica 插件，"
        "以及 Salesforce 在 AWS Marketplace 的销售额已突破 80 亿美元。该插件使用 AIforce——"
        "Salesforce 的接口层，用于把自身能力开放给外部 AI 工具。",
    ),
    "People must remain in control of the future": (
        "人类必须始终掌控未来",
        "OpenAI 提出共享 AI 安全标准的起点，以帮助确保随着 AI 能力增强，人类仍能保持掌控。",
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

    report.main()
    print("[fix_0400_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
