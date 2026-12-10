# -*- coding: utf-8 -*-
"""2026-12-11 02:00 例行巡检：定稿本轮新增 17 条资讯的 NLLB 机翻硬伤。

本轮 01:00~01:51 抓取新增 17 条英文资讯（含 1 条 12-10 回补），逐条核对
英文原文后定稿。典型硬伤：
  - Rogo $400M→「400 亿」、「$3.75B 估值→3.75 亿」金额完全颠倒（应为 4 亿 / 37.5 亿）
  - Kits AI 标题语义崩坏（「我的声音克隆歌词我从来没有歌过」）
  - normies→「规范的」（应为「普通人」）、crash course→「崩课程」
  - Gemini→「双子」系列误译、Databricks→「数据块」、Playground→「游戏场/游乐场」
  - 5 条译文为空（Google Transcribe / Miovision / Peter Harris / Grafana / DeepMind）

定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "New updates to SynthID Detector": {
        "title": "SynthID 检测器迎来新更新",
        "summary": "Google 更新 SynthID 检测器，新增对 C2PA 内容凭证的核验，并推出 Verify AI API。了解本次更新要点。",
    },
    "Playground is expanding to more countries and languages around the world.": {
        "title": "Google Playground 扩展至更多国家和语言",
        "summary": "Google Playground 新增覆盖 30 多个国家和 40 多种语言，无需编写代码即可制作并分享浏览器游戏。了解最新变化。",
    },
    "Search Live adds new visual responses for your voice conversations.": {
        "title": "Search Live 为语音对话新增视觉回应",
        "summary": "Google Search Live 现可提供视觉回应，以配合语音对话。了解详情。",
    },
    "Cryptography for normies": {
        "title": "给普通人的密码学入门",
        "summary": "上周，美国联邦政府称 AI 公司发现了保护互联网的部分加密算法中的弱点，但细节寥寥。面对接连不断的政府公告、新闻稿、报道以及社交媒体上的传言与猜测，人们难免担心 AI 会攻破加密；而不掌握一些基本术语，又很难听懂那些研究这些问题多年甚至数十年的密码学家在谈什么。这是一篇面向普通读者的速成课：从对称加密讲起。",
    },
    "Gemini Notebook upgrade promises 93% fewer hallucinations": {
        "title": "Gemini Notebook 升级，号称幻觉减少 93%",
        "summary": "Gemini Notebook（原名 NotebookLM）是 Google 最早的生成式 AI 产品之一。如今 Gemini 已融入几乎每一款 Google 产品与服务，但这款 AI 研究工具仍备受关注。Google 现已将 Gemini Notebook 迁移到最新的 Gemini 4 模型，称将使对话更实用、更准确。Google 从今秋开始发布 Gemini 4 系列模型，重新使其 AI 产品具备与其他顶尖实验室竞争的实力。虽然 Gemini 应用中更新的模型已提供基础笔记本功能，但把 Gemini 4 引入核心的 Gemini Notebook 产品可解锁更多能力。据 Google 称，Gemini Notebook 的输出将更贴合现实。",
    },
    "Oracle wants the database, not the model, to be the trust layer for agentic AI": {
        "title": "Oracle 希望由数据库、而非模型成为智能体 AI 的信任层",
        "summary": "随着企业将人工智能推向生产环境，AI 智能体正通过自然语言查询和工具连接直接访问业务数据。这一转变使数据库成为信任与治理的前线——这正是 Oracle 一直向客户强调的主张。",
    },
    "Vodafone takes end-of-life databases to the cloud": {
        "title": "沃达丰将即将淘汰的数据库迁上云",
        "summary": "对大型电信运营商而言，数据库现代化如今面临双重压力：多云架构，以及一波由 AI 发现的安全漏洞。但运营商不能每次数据库升级就让关键服务下线。正是这一限制，促使沃达丰集团与 Oracle 展开合作。",
    },
    "Rogo Raises $400M Series E at $3.75B Valuation to Expand Financial AI": {
        "title": "Rogo 以 37.5 亿美元估值完成 4 亿美元 E 轮融资，拓展金融 AI",
        "summary": "Rogo 完成 4 亿美元 E 轮融资，估值达 37.5 亿美元，用于扩展其 AI 平台及在金融机构部署该平台的团队。在 2026 年 12 月 10 日的公告中，该公司还披露年化经常性收入（ARR）已超过 1 亿美元，约为 2026 年初的六倍。本轮由 Bessemer Venture Partners 与 General Catalyst 联合领投。",
    },
    "Databricks Brings Genie Code CLI to General Availability": {
        "title": "Databricks 宣布 Genie Code CLI 正式可用",
        "summary": "Databricks 于 2026 年 12 月 10 日宣布 Genie Code CLI 正式可用，为客户提供一款用于数据和 AI 工作的本地终端智能体，无需另行订阅模型。它可在一次对话中编辑本地文件、运行命令和多步骤任务、查询 Databricks 数据并部署工作区资源。该智能体支持 macOS、Linux 和 Windows，并内置 Databricks 官方技能，可处理作业、流水线、模型和应用等资源。",
    },
    "Gleb Budman, Co-Founder and CEO of Backblaze – Interview Series": {
        "title": "Backblaze 联合创始人兼 CEO Gleb Budman 访谈",
        "summary": "Gleb Budman 是 Backblaze 的联合创始人兼 CEO，并担任董事会主席。自 2007 年公司创立以来，他一直领导这家企业。创办 Backblaze 之前，他曾在 SonicWall 和 MailFrontier 担任产品领导职务，积累了构建技术业务与云基础设施的经验。Backblaze 提供云存储与数据保护服务。",
    },
    "Kits AI Review: My Voice Clone Sang Lyrics I Never Sang": {
        "title": "Kits AI 评测：我的声音克隆唱出了我从未唱过的歌词",
        "summary": "如果你写歌，一定懂这种感觉：脑海里有一段旋律，手机里写着歌词，但 Demo 总不像你听到的那样。也许这首歌需要换个声音，又或者你的「录音棚」只是开着电视的房间里的一支笔记本麦克风。为每个念头请一位录音歌手并不现实。这正是 Kits AI 想解决的问题。",
    },
    "Google Adds C2PA Checks to SynthID and Launches Verify AI for Images": {
        "title": "Google 为 SynthID 增加 C2PA 校验，推出面向图像的 Verify AI",
        "summary": "SynthID 检测器现可检查上传的图像、视频和音频，既核验记录其来源与编辑历史的签名信息（即 C2PA 内容凭证），也检测肉眼不可见的 SynthID 水印，在一处提供两类不同的证据。Google 于 2026 年 12 月 10 日宣布这项更新，同时宣布 Google Cloud 的 Verify AI API 面向图像正式可用，不过 API 访问仍限于获批的白名单用户。",
    },
    "Google Launches Gemini Transcribe Models for Live and Batch Audio": {
        "title": "Google 推出 Gemini Transcribe 实时与批量音频转录模型",
        "summary": "开发者与企业可使用 Google 的 Gemini Transcribe Live 1 将实时通话转为流式文本，用 Gemini Transcribe 1 处理最长 8 小时的预录录音。Google 于 2026 年 12 月 10 日发布这两款模型，均可通过 Google AI Studio 和 Gemini API 使用，企业用户可通过 Gemini for Business 正式获取。",
    },
    "Miovision Radar Helps Traffic Signals Time Green Lights at High-Speed Intersections": {
        "title": "Miovision 雷达帮助交通信号灯在高速路口优化绿灯时长",
        "summary": "Miovision 新款路侧雷达可追踪驶近车辆，帮助信号灯判断何时延长绿灯。该公司提出的「减少碰撞」基准并非这款新产品的实测结果。",
    },
    "Peter Harris, CEO of Onclusive – Interview Series": {
        "title": "Onclusive CEO Peter Harris 访谈",
        "summary": "Peter Harris 是 Onclusive 的 CEO，曾任职于 Pipedrive、Intuit 和德勤，拥有跨领域的领导经验。他此前担任 Pipedrive 总裁及 Intuit 全球业务拓展负责人，深耕 SaaS 增长、合作伙伴关系与国际业务运营。Onclusive 为公关、传播和营销团队提供媒体情报工具与服务，将媒体监测、社交聆听、数据分析与传播工作流整合于一体。",
    },
    "Grafana Labs Releases Open-Weight Models for Observability and Agent Evaluation": {
        "title": "Grafana Labs 发布开放权重模型，用于可观测性与智能体评估",
        "summary": "其中一款模型帮助查询和调查遥测数据；另一款为智能体是否完成任务打分，并提供团队可自行运行的更小版本。",
    },
    "Accurate, robust transcription for real-world audio": {
        "title": "面向真实世界音频的精准、稳健转录",
        "summary": "",  # 源本身未提供摘要，留空由报告标注「该来源未提供摘要」
    },
    # 服务重启后首轮抓取再新增 2 条（01:57/01:59），同为 NLLB 机翻硬伤：
    # Anthropic→「人类化」、Deepfakes→「深度」、harnesses→「套件/管道」。
    "Anthropic Urges Developers to Strip Outdated Structure from Agent Harnesses": {
        "title": "Anthropic 敦促开发者从智能体套件中移除过时结构",
        "summary": "Anthropic 发布《Unhobbling Agent Harnesses》（为智能体套件松绑），主张智能体套件应移除旧版 Claude 模型所需的结构，因为前沿模型如今已能自检工作并处理更长的任务。这篇文章点出了只增成本、不提准确率的反模式，并附上配套的 prompt-audit 与 harness-audit 命令，供 Claude Code 使用。",
    },
    "Beyond Deepfakes: The Lesser-Known Security Risks of AI Photo Apps": {
        "title": "不止深度伪造：AI 照片应用鲜为人知的安全风险",
        "summary": "谈到 AI 生成图像的安全风险，人们往往首先想到深度伪造。从政治虚假信息到复杂的社会工程攻击，担忧多聚焦于生成式 AI 能产出什么，而非它使用了哪些数据。相比之下，消费级 AI 照片应用背后不断扩大的攻击面却鲜受关注。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
