# -*- coding: utf-8 -*-
"""10:00 例行巡检：人工定稿本轮新增 5 条的机翻硬伤。

NLLB 对专有名词与领域词存在系统性误译，本轮典型问题：
  - Momentic→「时刻」、Outset→「海外公司」（公司名被意译）
  - GoDaddy→「高达迪」（公司名被音译）
  - Series C→「C 系列资金」（融资轮次术语错误）
  - commits→「测试的承诺」、sessions→「会议」（研发指标语义错误）
  - NSA 条目源站摘要本身截断，按可用原文定稿，去掉悬空残片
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
STAMP = "1000patrol1203"

# 键为英文标题的唯一前缀（规避弯引号等字符差异），值为 (中文标题, 中文摘要)
FIX_BY_PREFIX = {
    "NSA urges faster post-quantum": (
        "NSA 敦促在 AI 进展下加快后量子密码部署",
        "美国国家安全局（NSA）今日敦促联邦政府更快采用后量子密码学。"
        "NSA 在官网发布的通知中分享了这一指导，备忘录面向运营国家安全系统的政府机构、其技术人员及供应商。",
    ),
    "Outset Raises $80M Series C": (
        "Outset 完成 8000 万美元 C 轮融资，扩建模拟实验室与研究业务",
        "Outset 于 2026 年 12 月 2 日宣布完成由 Scale Venture Partners 领投的 8000 万美元 C 轮融资，"
        "累计融资额达 1.31 亿美元，用于扩展 AI 辅助的客户调研与数字孪生（Digital Twins）模拟业务。"
        "新资金将用于扩建 Outset 模拟实验室（Simulations Lab）、壮大研究与客户体验产品线，并扩充全球市场进入团队。"
        "此轮融资距该公司上一轮 3000 万美元 B 轮融资不到一年。",
    ),
    "Momentic Uses OpenAI Models": (
        "Momentic 用 OpenAI 模型维护测试并发现 Bug",
        "OpenAI 在 2026 年 12 月 2 日发布的客户案例中称，Momentic 使用 GPT-6.2 Sol 与 GPT-6 Luna "
        "实现软件测试的自我维护，并借助其 AI 质量保证工程师 Mo。"
        "该案例称，2026 年 9 月至 11 月共测试了 120 万次代码提交；"
        "同期记录了超过 360 万次客户测试，以及覆盖 2,400 多家机构的 1.5 万余次 Mo 会话。",
    ),
    "How GoDaddy brings OpenAI Daybreak": (
        "GoDaddy 如何将 OpenAI Daybreak 融入日常安全工作",
        "GoDaddy 使用 OpenAI Daybreak 加速代码审查与漏洞分类，强化红队演练，并把安全测试嵌入产品开发流程。",
    ),
    "Momentic builds software tests": (
        "Momentic 打造随产品变化而自适应的软件测试",
        "Momentic 借助 GPT-6.2 Sol 与 GPT-6 Luna，让智能体测试工作流、排查应用 Bug、诊断故障等，"
        "把工程师从重复测试中解放出来，专注于功能开发。",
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

    save(DATA, data)
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    missing = set(FIX_BY_PREFIX) - matched_prefixes
    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX_BY_PREFIX)))
    if missing:
        print("[fix] 未命中前缀:", missing)
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX_BY_PREFIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
