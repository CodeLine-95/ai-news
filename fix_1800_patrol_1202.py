# -*- coding: utf-8 -*-
"""2026-12-02 18:00 例行巡检：定稿本轮新增 4 条 NLLB 机翻缺陷。

问题包括：品牌误译（Cloudflare→云、Coforge→库福、HPE→惠普、Hewlett Packard
Enterprise→惠普卡德企业公司）、术语错译（chatbots→聊天机、governance gates→治理门、
Workers Paid plan→工人付费计划、bot detection→尸检测）、语义崩坏。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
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
    "Cloudflare Open-Sources Its Kitesurf Browser Engine for AI Agents": (
        "Cloudflare 开源其面向 AI 智能体的 Kitesurf 浏览器引擎",
        "Cloudflare 已按三个月前的承诺，在 GitHub 上以 Apache 2.0 许可开源 Kitesurf——"
        "其基于 Rust 与 WebAssembly、面向 AI 智能体的浏览器引擎。该引擎支持 Chrome DevTools 协议，"
        "可配合 Wrangler 在本地运行，并能部署到 Workers 付费套餐，自身不提供任何身份验证机制。"
        "Reddit 上的智能体开发者提出疑问：一家以拦截机器人著称的公司的浏览器，能否通过机器人检测？",
    ),
    "Coforge’s Nuuron ADLC Adds Seven Governance Gates for AI Agents": (
        "Coforge 旗下 Nuuron ADLC 为 AI 智能体新增七道治理关卡",
        "Coforge 于 2026 年 12 月 2 日推出由 Nuuron 驱动的智能体开发生命周期（ADLC）平台。"
        "这套受治理的七阶段体系旨在将企业 AI 智能体从最初的商业意图一路带向验证、部署与上线运营，"
        "现已作为 Coforge Nuuron 企业自主化赋能套件的组成部分立即提供。此次发布瞄准的正是"
        "「能构建出智能体」与「敢把核心业务运营交给它」之间的信任鸿沟。",
    ),
    "HPE expands sovereign and AI cloud infrastructure with emphasis on control and cost": (
        "HPE 扩展主权云与 AI 云基础设施，强调管控与成本",
        "慧与科技（Hewlett Packard Enterprise）正在扩展其主权云与人工智能基础设施产品组合，"
        "新增能力让企业对 AI 工作负载的运行位置、自主智能体的行为边界，以及组织在 AI 推理上的支出"
        "拥有更大控制权。",
    ),
    "Children, AI, and chatbots": (
        "儿童、AI 与聊天机器人",
        "近期举办的阿瑟·米勒科学与伦理讲座聚焦具备人工智能能力的儿童玩具的最新进展，"
        "及其对童年与社会的影响。题为「人工伙伴：AI 玩具对童年未来意味着什么」的活动于 10 月 26 日周一"
        "在 MIT 欢迎中心举行，包含研究报告与小组讨论，由 MIT 科学、技术与社会（STS）项目教授兼负责人"
        "Eden Medina 主持。活动汇聚了来自产业界与学术界的领袖，共同探讨人工智能、AI 安全以及该技术的"
        "有效使用。Medina 在开幕致辞中描述了一个 AI 地位不容低估的世界。",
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

    print("[fix_1800_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
