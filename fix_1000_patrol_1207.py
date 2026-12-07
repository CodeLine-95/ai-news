# -*- coding: utf-8 -*-
"""10:00 例行巡检：人工定稿本轮新增 NSA 条目 + 存量 3 条 frontier lab 术语硬伤。

1) NSA told AI labs to halt AI-enabled encryption research（本轮新增 09:47）：
   - 「AI-enabled encryption research」译为「人工智能加密研究」尚可，但
     「as it mulls tighter restrictions」译为「因为它正在制定更严格的限制」
     把 mull（考虑）误作制定，应改为「同时考虑出台更严格限制」；
   - 摘要「对人工智能边境实验室实施严格控制的可能性调查加密标准」
     语序完全崩坏，需重写为通顺表述；frontier labs 应为「前沿实验室」。

2) 存量 3 条（2026-11-18 / 2026-11-12 / 2026-11-11）：
   - 「frontier lab(s)」统一由「边境实验室」改为「前沿实验室」；
   - Horizon3 摘要「自主透测试公司」「Horizon3s 透测试服务」「逆境智能」
     等硬伤一并修正为「自主渗透测试公司」「Horizon3 的渗透测试服务」
     「对抗智能」；「普尔杜大学」修正为「普渡大学」；
   - Anthropic 摘要「高飞行企业客户」「特殊的销周期」修正为
     「高端企业客户」「独有的热度周期」；SpaceXAI 保留原文（源文如此）。

同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化到代码层 manual_overrides.py，
最后调用 report.py 重生成摘要报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "1000patrol1207"

FIX = {
    "NSA told AI labs to halt AI-enabled encryption research as it mulls tighter restrictions": (
        "美国国家安全局要求 AI 实验室暂停 AI 加密研究，同时考虑出台更严格限制",
        "美国国家安全局（NSA）正考虑对 AI 前沿实验室的密码学标准研究施加严格管控。外界日益担忧，先进模型可能很快破解保护互联网大部分流量的加密协议。",
    ),
    "Token sticker shock pushes enterprises from frontier labs toward open-weight AI factories": (
        "Token 费用冲击推动企业从前沿实验室转向开放权重 AI 工厂",
        "在 AI 热潮中，企业一直争相锁定 GPU，但如今更艰难的决策发生在硬件之上。Token 账单、数据主权与模型选择，正日益决定哪些 AI 试点能真正投入生产——这一转变正在 SC26 超级计算会议上显现。戴尔科技公司。",
    ),
    "Horizon3 launches Adversarial Intelligence Frontier Lab built on NodeZero attack data": (
        "Horizon3 基于 NodeZero 攻击数据成立对抗智能前沿实验室",
        "自主渗透测试公司 Horizon3 AI Inc. 今日宣布成立新的对抗智能前沿实验室。该实验室将利用其渗透测试服务 NodeZero 的数据，该服务已被包括银行、联邦机构和医院在内的 7,000 多家组织使用。普渡大学的 Z. Berkay Celik 被任命为该实验室首任主任。",
    ),
    "Anthropic has its own AI-powered office suite now": (
        "Anthropic 现在也有了自家 AI 驱动的办公套件",
        "多年来，Anthropic 一直以专注企业和编码工具著称，吸引高端企业客户，并促使 OpenAI、SpaceXAI 和 Meta 等竞争对手的前沿实验室效仿其策略。今年早些时候，Claude Code 经历了一轮独有的热度周期。如今，Anthropic 正试图通过一套 AI 驱动的办公工具，将业务拓展到更多知识工作者群体。",
    ),
}


def main():
    for f in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(f, f + ".bak." + STAMP)

    d = json.load(open(DATA, encoding="utf-8"))
    items = d["items"]
    to = json.load(open(T_OVERRIDE, encoding="utf-8"))
    so = json.load(open(S_OVERRIDE, encoding="utf-8"))

    n_item = n_to = n_so = 0
    for it in items:
        en = (it.get("title") or "").strip()
        if en not in FIX:
            continue
        zh_title, zh_sum = FIX[en]
        if it.get("title_zh") != zh_title:
            it["title_zh"] = zh_title
            n_item += 1
        if it.get("summary_zh") != zh_sum:
            it["summary_zh"] = zh_sum
            n_item += 1
        it["translated"] = True
        it["method"] = "manual"
        if to.get(en) != zh_title:
            to[en] = zh_title
            n_to += 1
        if so.get(en) != zh_sum:
            so[en] = zh_sum
            n_so += 1
        print("[fix] 定稿:", it.get("date"), it.get("time"), en)

    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(to, open(T_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(so, open(S_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("[fix] news.json 字段更新 %d 处 / 标题覆盖 +%d / 摘要覆盖 +%d"
          % (n_item, n_to, n_so))

    r = subprocess.run([sys.executable, os.path.join(BASE, "report.py")],
                       cwd=BASE, capture_output=True, text=True)
    print("[fix] 报告重生成 rc=%d | %s" % (r.returncode, (r.stdout or r.stderr).strip()[:300]))

    r2 = subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                        cwd=BASE, capture_output=True, text=True)
    print("[fix] 覆盖表固化 rc=%d | %s" % (r2.returncode, (r2.stdout or r2.stderr).strip()[:300]))
    return 0 if r.returncode == 0 and r2.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
