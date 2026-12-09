# -*- coding: utf-8 -*-
"""2026-12-10 05:00 巡检：本轮整点抓取新增 8 条，NLLB 机翻硬伤人工定稿。

硬伤类型：
1) Tenstorrent -> 「网」/「讯」，Blackhole Galaxy -> 「黑洞星系」，weights -> 「重量」。
2) microcredentials -> 「微信认证」（应为「微证书」），HPE -> 「惠普」（应为 HPE）。
3) constituent pressure -> 「宪法压力」（应为「选民压力」）。
4) watermark -> 「水标」（应为「水印」），rates -> 「这些率」。
5) Astrocade/Hawley/Citadel 等专名音译生硬，统一为通行译名 + 原文括注。

三层覆盖：news.json 回填 + JSON 覆盖表（标题/摘要），随后 report.main() 重生报告。
"""
import json
import os
import report

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
N_JSON = os.path.join(BASE, "data", "news.json")

# (id, 定稿中文标题, 定稿中文摘要)
FIXES = [
    ("e812542416b37d6c3e19b441a165a137",
     "AI 的杰文斯悖论可能正在失去动力",
     "来自城堡证券（Citadel Securities）和企业支出平台 Ramp 的新研究表明，曾为 AI 基础设施支出热潮提供支撑的「杰文斯悖论」正开始显现裂痕。"),
    ("cd166e0cd463dc17310b28bb8d47c92c",
     "Astrocade 完成 6000 万美元 B-1 轮融资，扩张 AI 创作平台",
     "Astrocade 完成由红杉资本与 Peak XV 联合领投、谷歌风投（Google Ventures）参投的 6000 万美元 B-1 轮融资，用于扩张其 AI 驱动的游戏与互动内容平台。2026 年 12 月 9 日的融资公告使这家公司累计融资额达到 1.25 亿美元，用户数与游戏数量同步快速增长。"),
    ("3d983e879b04a5d414cbbb83e151ed32",
     "HPE 捐赠 1000 万美元，支持休斯顿大学扩展 AI 教学与研究",
     "这笔捐款将资助设立一个 AI 教授席位，支持现有的微证书（microcredentials）项目，并扩大面向研究人员的共享算力资源。"),
    ("0560ddbd3404cb57ad995031eb2f5a8f",
     "OpenAI 的 ChatGPT 文本水印在日常使用中可靠性不足",
     "OpenAI 的 textGrain 技术对未经编辑、带有水印的 GPT-5.4 样本检出率约为 90%。随机删除 20% 的词会使检出率降至 47%；用同义词替换约 6% 的词则降至 80%。这些检出率对日常使用而言可能过低，OpenAI 也承认在可靠检测与文本质量之间存在权衡。"),
    ("731f425f34835c323178a16364d91667",
     "Tenstorrent 将 Ideogram 4.6 Dev 引入 Blackhole Galaxy",
     "开发者现可通过 Tenstorrent Console，在 Tenstorrent Blackhole Galaxy 系统上使用 Ideogram 开放权重的 4.6 Dev 模型生成和编辑图像：1K 或 2K 图像每张 0.03 美元，4K 图像每张 0.06 美元。Tenstorrent 表示，该服务于 2026 年 12 月 9 日（模型发布当天）上线，距离其拿到模型权重并完成移植与延迟优化还不到一周；输入图像不额外收费，1K 与 2K 的定价与 Ideogram 低质量 API 档位持平。Ideogram 的 4.6 Dev 模型页面介绍了一个 93 亿参数的流匹配 transformer，可在 12 个采样步骤内将噪声转化为成品图像，输出最高可达 4096 × 4096 像素。它支持文生图生成以及基于参考图像的指令式编辑。可下载的 8 位与 4 位权重可装入单张 24 GB GPU，仅损失少量图像质量；4 位版本需要 NVIDIA 或 AMD GPU。"),
    ("5b4c68ecf056e92bea358f9c49f47d16",
     "OpenAI 开始在 ChatGPT 中推出暴力风险干预措施",
     "OpenAI 正在 ChatGPT 中引入自动警告、对话关闭和临时账号暂停等措施，针对那些对话中持续、令人担忧地执着于暴力的用户。OpenAI 于 2026 年 12 月 9 日宣布逐步推出，并强调仅仅讨论暴力本身并不构成结束对话的理由。这些措施在模型拒绝协助与永久停用账号之间提供了中间层级的应对。"),
    ("add8e33e111fa143aacbc00bcf40ce00",
     "Cloudflare 重写开源安全审计技能，用于 AI 代码审查",
     "2026 年 12 月 9 日，Cloudflare 发布了 security-audit-skill 的重写版本，为兼容的编码智能体提供一套脚本化工作流，用于审计代码仓库并用独立模型逐一核查所报告的每处弱点。使用 OpenCode、Claude Code、Codex 或 Pi/oh-my-pi 的开发者可对整个代码库执行审计或审查单项改动，采用现代通用模型而非专门的网络安全模型。该 MIT 许可的仓库需要 Node。"),
    ("b2b842cf9725987e656a55a5554abfe6",
     "霍利参议员提出数据中心暂停法案，为共和党人首次",
     "中期选举显示数据中心在选民中多么不受欢迎，共和党议员此后可能面临更大的选民压力。"),
]


def main():
    titles = json.load(open(T_JSON, encoding="utf-8"))
    summaries = json.load(open(S_JSON, encoding="utf-8"))
    news = json.load(open(N_JSON, encoding="utf-8"))
    by_id = {it["id"]: it for it in news["items"]}

    ok = 0
    for iid, zh_t, zh_s in FIXES:
        it = by_id.get(iid)
        if not it:
            print("[WARN] id 未找到:", iid)
            continue
        en = (it.get("title") or "").strip()
        titles[en] = zh_t
        summaries[en] = zh_s
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["method"] = "manual"
        it["translated"] = True
        ok += 1
        print("[FIX]", iid[:8], "->", zh_t)

    json.dump(titles, open(T_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(summaries, open(S_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(news, open(N_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("[OK] 定稿 %d 条；覆盖表 标题=%d 摘要=%d；news.json=%d 条"
          % (ok, len(titles), len(summaries), len(news["items"])))

    report.main()
    print("[OK] 报告已重生成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
