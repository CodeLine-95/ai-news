# -*- coding: utf-8 -*-
"""05:00 例行巡检：人工定稿 04:00 后新增 4 条的 NLLB 机翻硬伤。

典型问题：
- 「maps its agentic future」误译为「绘制了其未来的地图」，漏译 agentic，
  且把银行战略地图字面化；
- 「NBC Meet the Press」粘连为「NBCMeet」；
- Todd Blanche 译名在两条间不统一（布兰什/布兰奇），统一为「布兰奇」；
- 「highlight / 在亮点中」「显着」等生硬直译改为新闻中文表达。

同步写入 data/news.json 与两份 JSON 覆盖表，再经
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0500patrol1207"

FIX = {
    "AWS re:Invent 2026: AI Agents, Infrastructure and Databases Among the Highlights": (
        "AWS re:Invent 2026：AI 智能体、基础设施与数据库成为亮点",
        "2026 年 AWS re:Invent 大会于 11 月 30 日至 12 月 4 日在拉斯维加斯举行。人工智能在各项发布中占据重要位置：AWS 推出了新的基础模型，预览了用于构建和管理 AI 智能体的服务，并发布了面向 AI 工作负载的新基础设施。",
    ),
    "Beyond AI experimentation: Banco Santa Cruz maps its agentic future": (
        "超越 AI 试验：圣克鲁斯银行勾勒其智能体化未来",
        "多米尼加共和国规模最大、增长最快的私营银行之一正准备扩大人工智能的应用。圣克鲁斯银行采取渐进式推进策略，确保在数据安全与隐私方面建立必要的管控措施。",
    ),
    "Attorney General Todd Blanche doesn’t think Nvidia committed any crimes": (
        "美国司法部长托德·布兰奇认为英伟达未犯下任何罪行",
        "美国司法部长在多个周日新闻节目中为英伟达辩护。",
    ),
    "SNL lampoons the ‘bipartisan whoopass’ of Jensen Huang’s Senate hearing": (
        "《周六夜现场》调侃黄仁勋参议院听证会上「两党都挨批」",
        "这恐怕在所难免。",
    ),
    "NSA Considers Security Clearances for Sensitive AI Cryptography Work": (
        "美国国家安全局考虑为敏感 AI 加密工作发放安全许可",
        "路透社于 2026 年 12 月 6 日报道称，美国国家安全局（NSA）正考虑为从事敏感加密研究的 AI 行业人员发放安全许可。相关建议还包括让 NSA 首次获取 AI 辅助取得的重大破译成果，并限制商业 AI 用户发现加密算法弱点的能力。",
    ),
    "Blanche Says DOJ Currently Has No Evidence of Nvidia Crimes": (
        "布兰奇称司法部目前尚无英伟达犯罪的证据",
        "美国司法部长托德·布兰奇在 2026 年 12 月 6 日接受 NBC《Meet the Press》采访时表示，司法部没有证据表明英伟达或首席执行官黄仁勋犯下罪行，同时证实针对下游企业如何将英伟达服务器转移至中国的多项调查正在进行。他的判断是在黄仁勋国会作证后作出的，且明确属于阶段性结论：出口管制调查仍在进行，新证据仍可能导致指控。",
    ),
}


def main():
    # 备份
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
        if to.get(en) != zh_title:
            to[en] = zh_title
            n_to += 1
        if so.get(en) != zh_sum:
            so[en] = zh_sum
            n_so += 1

    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(to, open(T_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(so, open(S_OVERRIDE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("[fix] news.json 字段更新 %d 处 / 标题覆盖 +%d / 摘要覆盖 +%d"
          % (n_item, n_to, n_so))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
