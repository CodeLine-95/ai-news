# -*- coding: utf-8 -*-
"""04:00 巡检：定稿本轮 6 条 NLLB 机翻硬伤。

04:00 整点抓取新增 6 条，机翻存在明显硬伤：
- Anthropic → 「人类」、Shares → 「股票」、Multi-Metric → 「多度度度量」；
- Post-quantum → 「量子加密后的」、fall to → 「影响」；
- AWS → 「Amazon 网络服务」、SPIFFE 框架名被拆碎；
- UBS 19.7 trillion → 「197.7 万亿」（应为 19.7 万亿）；
- Chinese University of Hong Kong → 「香港中国大学」（应为香港中文大学）；
- activation steering → 「激活方向性」（应为激活引导）、jailbreak 未译。

沿用定点定稿（全量重译会覆盖历史人工定稿），写入 news.json +
两覆盖表 + 报告，随后用 regen_overrides.py 同步代码层覆盖表。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0400patrol1205"

# (英文标题片段, 定稿中文标题, 定稿中文摘要)
FIX = [
    (
        "Ars Live: How to make sure AI benefits society",
        "Ars Live：如何确保 AI 造福社会",
        "大型 AI 公司彼此竞争激烈，在许多事情上未必能达成一致。但有一件事他们众口一词："
        "他们正在开发的技术将颠覆整个社会。然而到目前为止，社会在制定具体计划或政策方面的回应出奇缓慢，"
        "这种行动缺失与普遍反监管的特朗普政府的治理理念十分契合。情况未必非得如此。"
        "拜登政府曾发布《AI 权利法案》路线图，随后据此签署行政命令，以规范其对快速发展的行业的监管方式。"
        "这些文件旨在推动这样的理念：除其他事项外，这些系统的用户应受到保护，免受歧视和其他伤害，其隐私也应得到保护。",
    ),
    (
        "Post-quantum encryption upgrades could fall to cloud AI agents",
        "后量子加密升级或交由云端 AI 智能体完成",
        "有警告称人工智能可能削弱当今的加密技术，这已将后量子加密从一项长远规划任务变成紧迫的工程任务。"
        "难点与其说是新的数学原理，不如说是必须改造的系统数量之庞大。",
    ),
    (
        "AWS IAM Previews SPIFFE Identities for AI Agents and Workloads",
        "AWS IAM 预览面向 AI 智能体与工作负载的 SPIFFE 身份",
        "亚马逊云科技（AWS）于 2026 年 12 月 4 日推出 IAM 智能体与工作负载身份预览版，"
        "为每个受支持的 AI 智能体和工作负载赋予唯一身份。AWS 安全博客公告称，"
        "AWS 安全令牌服务（STS）在签发短期凭证前会核验证明材料，从而让基于工作负载自身的身份取代长期有效的密钥。"
        "该预览版采用「人人可用的安全生产身份框架」（SPIFFE），配合 JSON Web 令牌（JWT）与 X.509 证书使用。",
    ),
    (
        "Anthropic Shares Loss Curve and Proposes Multi-Metric AI Pacing",
        "Anthropic 公开预训练损失曲线，提议用多指标把控前沿 AI 节奏",
        "Anthropic 于 2026 年 12 月 4 日公布其预训练损失曲线，并提议用多项能力与风险指标——"
        "而非仅凭预训练损失——来把控前沿 AI 的发展节奏。联合创始人兼首席科学官 Jared Kaplan 表示，"
        "若只限制损失而不约束强化学习（RL），就会忽略训练后的能力增长，并可能助长更多的强化学习投入。",
    ),
    (
        "World's wealthiest investors are putting AI at the center of their riskiest future bets",
        "全球最富有的投资者将 AI 置于风险最高的未来押注核心",
        "根据瑞银（UBS）《亿万富翁抱负报告》，全球亿万富翁的财富增长了近 25%，达到创纪录的 19.7 万亿美元。"
        "440 位所谓的「登月」亿万富翁正将近 40% 的资本投入 AI。他们的财富增速是全体亿万富翁的两倍，"
        "近四分之三的人计划向高风险的未来项目投入更多资金。",
    ),
    (
        "IBM Research Finds Benign Activation Steering Raises Jailbreak Risk",
        "IBM 研究：良性激活引导也会提高越狱风险",
        "IBM Research 于 2026 年 12 月 4 日报告，其与香港中文大学的联合研究发现，"
        "良性激活引导可能削弱语言模型的安全防护。在一项实验中，顺从性引导将 Llama-3-8B-Instruct "
        "对直接有害请求的攻击成功率从 4% 提高到 36%。这篇 NeurIPS 2026 论文将这类意外的安全退化称为「引导外部性」。",
    ),
]


def backup(path):
    if os.path.exists(path):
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
    for frag, title_zh, summary_zh in FIX:
        hit = None
        for it in data.get("items", []):
            if frag in it.get("title", ""):
                hit = it
                break
        if not hit:
            print("[fix] 警告：未命中条目 %r" % frag, flush=True)
            continue
        en = hit["title"]
        hit["title_zh"] = title_zh
        hit["summary_zh"] = summary_zh
        hit["method"] = "manual"
        hit["translated"] = True
        hit.pop("needs_retranslate", None)
        hit.pop("retranslate_attempts", None)
        titles[en] = title_zh
        summaries[en] = summary_zh
        fixed += 1
        print("[fix] 定稿：%s" % title_zh, flush=True)

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("[fix] 回填 %d 条人工定稿；两覆盖表已更新" % fixed, flush=True)
    assert fixed == len(FIX), "定稿条数不符"

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
