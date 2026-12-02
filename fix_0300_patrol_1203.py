# -*- coding: utf-8 -*-
"""03:00 例行巡检：人工定稿本轮新增条目的机翻硬伤并写入覆盖表。

NLLB 对专有名词与领域词存在系统性硬伤，本轮（2026-12-03 03:00 抓取）
典型问题：Anthropic→人类、Riemann→里曼、Context→文本/环境、
Enchanted Tools→迷人的工具、Valstad/Novarc 音译破碎、Mirokaï→米洛卡伊等。
人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0300patrol1203"
TZ = timezone(timedelta(hours=8))

# 键为英文标题的唯一前缀（规避弯引号等字符差异），值为 (中文标题, 中文摘要)
FIX_BY_PREFIX = {
    "Context layers put the graph back at the center": (
        "上下文层让「图」重新成为企业数据栈的核心",
        "图嵌入正在揪出那些躲过传统分析引擎的欺诈团伙，这是关系数据重塑企业 AI 的早期迹象。"
        "随着智能体从回答问题转向采取行动，连接客户、交易与系统的上下文，正变得与模型本身同样珍贵。",
    ),
    "Anthropic Study Links Intentional Claude Use": (
        "Anthropic 研究：有意识地使用 Claude 与更高幸福感相关",
        "Anthropic 于 2026 年 12 月 2 日发布一项观察性研究，发现在 2,192 名 Claude 用户中，"
        "「有意识地使用 AI」比使用量本身与自述幸福感关联更紧密。对 624 名参与者为期六个月的随访还发现，"
        "他们对自己技能的信心出现轻微但具统计显著性的下降。Anthropic 所说的「意向性」涵盖主动选择、"
        "对使用过程的掌控，以及在不依赖 AI 的情况下完成任务的能力。",
    ),
    "Novarc to Add Adaptive Welding AI": (
        "Novarc 将为 Valstad 的造船机器人引入自适应焊接 AI",
        "Novarc Technologies 于 2026 年 12 月 2 日宣布，已与 Valstad 签署谅解备忘录（MOU），"
        "将其 NovAI 自适应焊接平台集成到用于海事与国防领域的机器人造船系统中。"
        "该消息是在新奥尔良举行的国际工作船展（International WorkBoat Show）上公布的。",
    ),
    "AWS Context Goes Generally Available": (
        "AWS Context 正式可用，为企业智能体提供免费共享图谱",
        "AWS 宣布 AWS Context 正式商用（GA）。这项服务会构建一张共享的上下文图谱，"
        "描述组织内数据、术语与规则之间的关联，让智能体查询这张图谱，而非仅依赖手写的提示词与技能。"
        "据 AWS 称，对符合条件的第一方数据库与分析服务，创建和存储这类图谱不额外收费。",
    ),
    "Pre-AI prize rules leave the Clay Mathematics Institute": (
        "AI 参与黎曼猜想证明，旧奖金规则让克莱数学研究所难判 100 万美元归属",
        "由于 Anthropic 的 Claude 深度参与了证明过程，克莱数学研究所（Clay Mathematics Institute）"
        "正在审查这份黎曼猜想解答是否仍有资格获得 100 万美元奖金。数学家 Levent Alpöge 提供了核心思路，"
        "AI 负责执行推演。该奖项在 AI 出现之前制定的规则，并未涵盖这种情况。",
    ),
    "Enchanted Tools Seeks Buyer for Mirokaï": (
        "Enchanted Tools 进入司法清算，为其 Mirokaï 机器人业务寻找买家",
        "Enchanted Tools 在 2026 年 12 月 2 日的 LinkedIn 声明中表示，因未能完成维持运营所需的融资，"
        "公司已进入司法清算程序。这家巴黎机器人公司正为其 Mirokaï 社交机器人业务寻找买家，"
        "收购报价须于 2026 年 12 月 11 日前提交。公司计划运营至 12 月中旬，团队在出售期间仍保持运转。",
    ),
    "CFOs rethink AI investments": (
        "首席财务官重新思考 AI 投资，以获取全企业范围的回报",
        "AI 投资策略越来越要求首席财务官（CFO）跳出单个项目，评估技术如何在整个企业范围内创造价值。"
        "随着 AI 融入运营工作流，传统的预算周期与部门级回报衡量方式，可能已无法反映其全部影响。",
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

    # 校正本轮时间戳：last_update 反映真实抓取时刻，next_update 指向下一整点
    now = datetime.now(TZ).replace(second=0, microsecond=0)
    nxt = now.replace(minute=0) + timedelta(hours=1)
    data["last_update"] = now.isoformat()
    data["next_update"] = nxt.isoformat()

    save(DATA, data)
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    missing = set(FIX_BY_PREFIX) - matched_prefixes
    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX_BY_PREFIX)))
    if missing:
        print("[fix] 未命中前缀:", missing)
    print("[fix] last_update=%s next_update=%s" % (data["last_update"], data["next_update"]))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX_BY_PREFIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
