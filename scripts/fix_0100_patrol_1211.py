# -*- coding: utf-8 -*-
"""01:00 例行巡检修复：整点抓取入库的 15 条新资讯 NLLB 机翻硬伤人工定稿。

硬伤类型（实测）：
- 专名误译：TaskUs→「任务组」、Runlayer→「运行器」、MINML→「密 ML」、
  ZaiNar→「赛纳尔/纳」、Quo→「考/科」、SAS→「萨斯」、Muse→「穆斯」
- 数字错乱：VA「1 万用户/1000 项目」被对调、313 million→「31300 万」
- 语义崩坏：frontier→「边境」、dwarf planet→「矮星」、
  Series B→「B 系列」、post-money valuation→「资金后估值」、
  carrier→「运输商」、human agents→「人类智能体」
- 病句：Quo 标题主谓倒置、VA 标题「现代化化」、GSA「CUBE12 月」

覆盖三层（与历史巡检一致）：
1) data/news.json 内条目直接回填（立即生效）
2) data/titles_override.json / data/summaries_override.json（持久卷 JSON 层）
3) scripts/regen_overrides.py 同步到 manual_overrides.py（代码层，随发布生效）
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

# (英文原标题唯一片段, 定稿标题, 定稿摘要)
FIXES = [
    (
        "Our work with the Farm Bureau to support U.S. farmers",
        "Google 与美国农业局联合会合作，支持美国农民",
        "我们正与美国农业局联合会（American Farm Bureau Federation）合作，扶持农村初创企业、提供免费培训，并直接倾听农民的声音。",
    ),
    (
        "Muse now integrates with Adobe, HubSpot",
        "Muse 现已接入 Adobe、HubSpot 等更多商业平台",
        "Muse 此前已可对接 Shopify、Slack 等数十款热门商业应用，如今还将连接 Adobe、Airtable、Gusto、Hootsuite、HubSpot、Xero 和 Zendesk。",
    ),
    (
        "Home Services Lead in AI Receptionist Adoption",
        "Quo 报告：家庭服务行业在 AI 接线员采用率上领先",
        "Quo 分析了 3.13 亿通电话，发现家庭服务企业在 AI 接线员（AI receptionist）的采用上走在前列，而其规模最小的客户对 AI 依赖最深。",
    ),
    (
        "VA Modernizes Medical Research Platform",
        "美国退伍军人事务部拟借 SAS Viya 共享服务现代化医学研究平台",
        "美国退伍军人事务部（VA）正借助 SAS Viya 对其医学研究证据平台进行现代化改造，计划通过一项共享服务支持超过 1 万名用户、开展 1000 多个医学研究项目。SAS 于 2026 年 12 月 10 日宣布该项目，将 Viya 描述为一个数据与 AI 平台，旨在帮助研究人员厘清医学证据的含义、所支持的行动及其原因。",
    ),
    (
        "LlamaIndex Releases OCRia-Nano-1.5",
        "LlamaIndex 发布 OCRia-nano-1.5，可在 CPU 上解析文档",
        "开发者现在可在本地 CPU 上运行 LlamaIndex 的 OCRia-nano-1.5，将扫描页面与 PDF 转为 Markdown、结构化 JSON 或纯文本，无需把文档发送到云服务。该管线于 2026 年 12 月 10 日发布，拥有 3200 万参数、体积 55 MB，采用开放权重，可通过 LiteParse 获取，但其许可证限制了部分商业用途。LlamaIndex 称其文本与表格准确率高于 OCRia-nano-1.0，不过在其自身对比中，更大的 GPU 解析器在若干项测试中仍占优。因此这次升级改善了本地处理能力，但并未消除处理难文档时准确率与硬件之间的取舍。",
    ),
    (
        "Black Forest acquires frontier robotics lab Mimic",
        "黑森林实验室收购前沿机器人实验室 Mimic，打造下一代学习系统",
        "以 FLUX 开源图像与视频生成 AI 模型闻名的 Black Forest Labs Inc. 今日宣布，已收购总部位于苏黎世的机器人学习公司 Mimic Robotics AG。双方未披露收购金额，仅称这是一笔「九位数交易」。",
    ),
    (
        "TaskUs Tests DeepL Voice Translation",
        "TaskUs 在实时客服通话中测试 DeepL 语音翻译",
        "TaskUs 与 DeepL 正在美国和欧洲测试实时语音翻译，应用于由人工客服处理的配送与酒店业支持通话。",
    ),
    (
        "Runlayer Raises $90M Series B",
        "Runlayer 完成 9000 万美元 B 轮融资，扩展企业 AI 智能体治理工具",
        "这家初创公司于 2026 年 12 月 10 日宣布，已完成 9000 万美元 B 轮融资，用于扩展其企业 AI 智能体治理工具。本轮由 ICONIQ 领投，使其累计融资额达到 1.32 亿美元；Runlayer 意在跟上 AI 原生企业和《财富》500 强企业的需求。Headline 作为新投资方加入，原有投资方 Khosla Ventures 和 Felicis 再度参投。",
    ),
    (
        "Uğur Kaner, Founder of Reflow",
        "Reflow 创始人 Uğur Kaner 访谈",
        "Uğur Kaner 是 Reflow 的创始人，此前曾联合创立 Collective。这位拥有产品、设计与工程背景的连续创业者，是在 Collective 扩张过程中体会到理解与改进后台工作流程的困难后创办了 Reflow。Reflow 为企业运营团队提供劳动力与工作流智能软件。",
    ),
    (
        "Instinct brings its AI agent to Google Messages",
        "Instinct 将其 AI 智能体带入 Google Messages，支持 RCS",
        "这款 AI 助手正通过与 Google 的合作扩大覆盖范围，用户可通过 RCS 与其交互，无需下载新应用。",
    ),
    (
        "Claude helped a researcher find a dwarf planet candidate",
        "Claude 帮助研究人员在公开数据中发现一颗「近在眼前」的矮行星候选天体",
        "一名研究人员借助 Anthropic 的 Claude Fable 5.2，在不到五小时内从公开天文学档案中发现了一颗矮行星候选天体。该天体直径估计为 700 至 900 公里，约为冥王星的三分之一，并已由 MIT 团队独立确认。更多被忽视的天体或许就藏在现有数据档案中，等待 AI 去发现。",
    ),
    (
        "Physical AI perception startup Lyte",
        "物理 AI 感知初创公司 Lyte 推出「现实转仿真」方案，助力机器人训练",
        "机器人感知初创公司 Lyte AI Inc. 宣布推出一套「现实转仿真」解决方案，可捕捉物理空间、在三维空间中重建，并将其转化为可直接用于仿真的环境。",
    ),
    (
        "MINML Secures $9M Seed Capital",
        "MINML 获 900 万美元种子轮融资，用于公司自有关键矿产项目",
        "MINML 正从出售 AI 勘探服务转向收购并推进自有关键矿产项目。这家总部位于伦敦的公司于 2026 年 12 月 10 日宣布完成 900 万美元种子轮融资。资金将用于识别和收购潜在矿产资产，通过实地工作和初步钻探验证目标。",
    ),
    (
        "What to expect during the GSA Awards Celebration",
        "GSA 颁奖典礼看点前瞻：12 月 15 日锁定 theCUBE 会后报道",
        "随着计算需求上升重塑芯片制造商的竞争格局，半导体行业创新正迈入新阶段。AI 基础设施的快速扩张为成熟企业和新兴技术供应商创造了机会。与此同时，这一增长也让全球半导体生态系统面临更大压力，需要交付可扩展、经济上可行的解决方案。",
    ),
    (
        "ZaiNar Raises $190M Series A2",
        "ZaiNar 以 35 亿美元估值完成 1.9 亿美元 A2 轮融资，扩大运营商部署",
        "ZaiNar 已完成 1.9 亿美元 A2 轮融资，投后估值达 35 亿美元。该公司致力于让现有无线网络成为物理 AI 的共享定位层——即在现实世界中自主移动和工作的智能机器。这家位于加州贝尔蒙特的公司于 2026 年 12 月 10 日宣布该融资，计划扩大运营商部署、扩充工程团队并加速其物理 AI 平台的开发。",
    ),
]


def main():
    npath = os.path.join(DATA, "news.json")
    tpath = os.path.join(DATA, "titles_override.json")
    spath = os.path.join(DATA, "summaries_override.json")

    db = json.load(open(npath, encoding="utf-8"))
    items = db["items"] if isinstance(db, dict) else db
    tov = json.load(open(tpath, encoding="utf-8")) if os.path.exists(tpath) else {}
    sov = json.load(open(spath, encoding="utf-8")) if os.path.exists(spath) else {}

    changed = 0
    for frag, title_zh, summary_zh in FIXES:
        hit = None
        for it in items:
            if frag in (it.get("title") or ""):
                hit = it
                break
        if hit is None:
            print("MISS:", frag)
            continue
        en = (hit.get("title") or "").strip()
        hit["title_zh"] = title_zh
        hit["summary_zh"] = summary_zh
        hit["translated"] = True
        hit["method"] = "nllb+manual"
        tov[en] = title_zh
        sov[en] = summary_zh
        changed += 1
        print("fixed:", hit.get("date"), hit.get("time"), en[:60])

    with open(npath, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    with open(tpath, "w", encoding="utf-8") as f:
        json.dump(tov, f, ensure_ascii=False, indent=2)
    with open(spath, "w", encoding="utf-8") as f:
        json.dump(sov, f, ensure_ascii=False, indent=2)

    print("changed:", changed, "/", len(FIXES))
    print("title overrides:", len(tov), "summary overrides:", len(sov))


if __name__ == "__main__":
    main()
