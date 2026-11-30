# -*- coding: utf-8 -*-
"""2026-12-01 01:00 例行巡检：定稿本轮新增 25 条 NLLB 机翻缺陷。

问题包括：品牌误译（Apple→果、Nvidia→纳维迪亚/诺维迪亚、Gigabyte→吉加拜特、
Meshy→梅西/梅希、Experian→经验）、术语错译（guardrails→警卫轨、AI training→培训、
checkout button→支付按、acqui-hires→收购员工）以及 4 条漏译。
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
    "Rival Security Raises $10M Seed Round for Pay-Per-Success Cybersecurity Agents": (
        "Rival Security 完成 1000 万美元种子轮融资，推出按效果付费的网络安全智能体",
        "网络安全初创公司 Rival Security 于 2026 年 11 月 30 日宣布完成 1000 万美元种子轮融资，由 CRV 领投。"
        "公司构建的平台让企业能在网络安全运营中搭建并运行 AI 智能体，并采用「按成功付费」模式："
        "客户只为成功、高置信度的智能体运行付费。Maple Capital、Squared Circle Ventures 以及 Vercel CEO Guillermo Rauch 也参与投资。",
    ),
    "We're rolling out a new model training control for Search Services History.": (
        "我们正在推出面向搜索服务历史记录的新模型训练控制选项",
        "通过新的 Google 数据设置，用户可以选择退出 AI 训练，同时保留自己的搜索、地图和购物历史记录。",
    ),
    "Rival Security raises $10M to charge customers only when its agents succeed": (
        "Rival Security 融资 1000 万美元：只有智能体成功时才向客户收费",
        "网络安全工具的投资回报率往往难以衡量：企业买下自认为防护最好的软件，安装后就只能等待并祈祷不发生泄露。"
        "初创公司 Rival Security Inc. 试图改变这一点——按智能体成功完成任务来收费。",
    ),
    "Now Jensen Huang says Nvidia will get tough on AI export controls": (
        "黄仁勋称英伟达将强化 AI 出口管制合规",
        "英伟达 CEO 黄仁勋宣布，公司将「强化」本应阻止受禁国家获取其最先进 AI 芯片的合规、培训与运营流程。"
        "英伟达将新设三个职位：首席合规官、首席安全官以及全球情报/国家安全（GINS）副总裁。"
        "合规官向 CEO 和董事会汇报，另外两个职位向 CEO 汇报。黄仁勋仍需就自身行为及英伟达 AI 硬件的分发情况接受质询。",
    ),
    "Apple strikes deals with news publishers to make Siri AI more useful": (
        "Apple 与新闻出版商达成协议，让 Siri AI 更实用",
        "在其他 AI 公司因使用新闻内容而面临诉讼之际，Apple 正与主要媒体品牌及地方媒体建立合作伙伴关系。",
    ),
    "Google Adds AI Training Opt-Out for Search Services History": (
        "Google 为搜索服务历史记录新增 AI 训练退出选项",
        "Google 于 2026 年 11 月 30 日宣布推出一项设置：用户可以保留搜索服务历史记录，"
        "同时选择不让未来在搜索、地图和购物中的活动用于训练生成式 AI 模型。"
        "Google 计划在未来几个月内全球推出该选项，设置将通过搜索服务历史页面管理。",
    ),
    "IBM Releases Granite Embedding Vision R2 for Page-Image Retrieval": (
        "IBM 发布 Granite Embedding Vision R2，用于从页面图像检索文档",
        "IBM 于 2026 年 11 月 30 日发布 Granite Embedding Vision R2——一个 7.48 亿参数模型，"
        "可直接从图像中检索文档页面，无需 OCR、版面分析或分块。IBM 称，在单块 NVIDIA H200 上每秒可编码 35.3 页图像，"
        "在八个视觉文档基准上的平均 nDCG 为 0.721。模型接受文本查询，一次前向传播即以两种方式表示每个页面："
        "一个 768 维向量（每页约 1.5 KiB）用于向量相似度搜索，以及用于 MaxSim 后期交互的表示。",
    ),
    "Hardshell Secures $5M in Seed Capital for Regulated AI Rollouts": (
        "Hardshell 获得 500 万美元种子资金，用于受监管行业的 AI 落地",
        "Hardshell 于 2026 年 11 月 30 日宣布完成 500 万美元种子融资，由 Moonshots Capital 与 Good Growth Capital 联合领投。"
        "VTC Ventures、CAV Angels、Front Porch Venture Partners、Blu Ventures 以及其他现有投资人和天使投资人也参与其中。"
        "公司表示，这笔资金将用于在安全与监管要求使组织对采用 AI 保持谨慎的行业中加速交付。",
    ),
    "IBM Releases Granite Docling V2 for Structured Document Conversion": (
        "IBM 发布 Granite Docling V2，用于结构化文档转换",
        "IBM 的 Docling 团队于 2026 年 11 月 30 日发布 Granite Docling V2——两个紧凑型视觉语言模型，"
        "可将页面图像转换为结构化文档。其中 2B 版本侧重精度，500M 版本则面向大型文档集合的高吞吐转换。",
    ),
    "Why Agentic Commerce Needs More Than a Checkout Button": (
        "为什么智能体商务需要的远不止一个结账按钮",
        "今年支付行业发生了重大转变：OpenAI 与 Plaid 合作在 ChatGPT 中支持金融业务，"
        "American Express 发布智能体商务开发工具包并计划把购买保护扩展到注册 AI 智能体的合格交易。"
        "这些与其他数十项行业公告一起，显著推动了交易运行方式的演进。",
    ),
    "Taiwan’s Gigabyte says Nvidia server reportedly in China was shipped to Malaysia": (
        "中国台湾技嘉表示，据报出现在中国的英伟达服务器原本发往马来西亚",
        "技嘉表示，据报在中国发现的一台英伟达 AI 服务器最初是发给一位马来西亚客户的。",
    ),
    "Burnham Creates AI Cabinet Committee and Proposes Global Guardrails": (
        "英国首相伯纳姆成立 AI 内阁委员会并提出全球护栏方案",
        "据英国首相办公室报道，英国首相安迪·伯纳姆于 2026 年 11 月 30 日在联络委员会会议上宣布成立 AI 内阁委员会，"
        "并提出四项国际护栏提案。他警告说，前沿 AI 最终可能以人类无法完全理解或可靠控制的方式实现自我改进。"
        "伯纳姆将兼任委员会主席，该委员会旨在扩大 AI 的收益，同时管理其风险。",
    ),
    "Anthropic delays its next AI model as Amodei calls for laws to slow the frontier": (
        "Anthropic 推迟下一代 AI 模型，Amodei 呼吁立法为前沿发展踩刹车",
        "Anthropic 已将下一代模型的预训练推迟六周，但批评者指出，该公司的游说活动与泄露的法案草案讲述了另一个故事。",
    ),
    "Slack vs. Notion: Team Conversation or a Shared Knowledge Base?": (
        "Slack 与 Notion：团队对话还是共享知识库？",
        "一条有用的答案在发布当天很容易找到，三个月后却往往难以解释。Slack 与 Notion 从不同方向解决这个问题："
        "Slack 让员工与持续流动的工作保持连接，Notion 则为团队提供整理可长期复用资料的空间。"
        "快速结论：若看重沟通、快速答疑和跨组织协调，选 Slack。",
    ),
    "AWS introduces AI-native office suite and Kiro integration for Amazon Quick": (
        "AWS 推出 AI 原生办公套件，并为 Amazon Quick 加入 Kiro 集成",
        "亚马逊云科技（AWS）今日发布 AI 原生办公套件，以及其 AI 助手 Amazon Quick 的生产力更新，"
        "让员工与智能体可以直接在文档、电子表格和演示文稿中协同工作。",
    ),
    "Ottonomy Deploys Ottobot Delivery Platform at Resorts World Sentosa": (
        "Ottonomy 在新加坡圣淘沙名胜世界部署 Ottobot 配送平台",
        "Ottonomy 于 2026 年 11 月 30 日宣布，与新加坡合作伙伴 TAG Industrial 一起，在圣淘沙名胜世界（RWS）部署 Ottobot 自主配送平台。"
        "RWS 通过其 SYMBIOSIS 生活实验室在两年内投入 500 万新元用于 AI 与机器人技术，此次部署把机器人配送带入度假村运营流程。"
        "Ottobot 曾在该度假村 2026 年 11 月 25 日举行的 SYMBIOSIS 启动仪式上亮相，TAG Industrial 作为技术合作伙伴参与。",
    ),
    "What to expect during AWS re:Invent: Join theCUBE Dec. 2–4": (
        "AWS re:Invent 值得期待什么：theCUBE 12 月 2 日至 4 日报道",
        "生产环境的 AI 会对企业系统提出原型阶段很少暴露的要求。让智能体在企业范围内工作，会带出另一类问题。"
        "亚马逊云科技（AWS）已让企业更容易在自己的 AWS 账户中查找和编目 AI 智能体及其工具。",
    ),
    "Meshy Introduces Desktop AI Agent for Models with Moving Parts": (
        "Meshy 推出桌面 AI 智能体，可生成带活动部件的 3D 模型",
        "Meshy 于 2026 年 11 月 30 日推出 Meshy Agent 桌面应用。这款面向 Apple 芯片 Mac 的开放测试版 AI 应用，"
        "只需一句话和可选参考图，就能生成可打印的 3D 模型（包括带活动部件的物体），并完成打印设置。"
        "应用在用户本机运行 Blender 和切片软件——后者把模型转换为打印机指令。这种本地访问同时支持机构构建与打印准备。",
    ),
    "Nvidia tightens chip controls with new hires and tracking requirements": (
        "英伟达通过新聘高管与追踪要求收紧芯片管控",
        "该公司表示：「我们期待与国会和政府合作，打击走私和转卖。」",
    ),
    "AI Can Generate Code. Engineering Still Has to Prove It.": (
        "AI 能生成代码，但工程仍需证明其可靠性",
        "多年来，软件行业以模型能力衡量 AI 编程的进展：更大的上下文窗口、更强的推理、更高的基准分数，"
        "以及无需中途指令即可承担更多开发任务的智能体。这些进步很重要，正在改变软件的构建方式。"
        "但它们并未解决工程组织今天面临的核心挑战：生产软件必须把可信度内建其中。",
    ),
    "PwC Plans Intelligent Cloud Group with AWS for Enterprise AI": (
        "普华永道计划与 AWS 组建智能云集团，面向企业 AI",
        "普华永道在 2026 年 11 月 30 日的公司新闻稿中宣布，与亚马逊云科技（AWS）签署为期三年的战略合作协议，"
        "其中包括成立全球智能云集团，把智能体 AI 嵌入业务流程并支持企业级规模化部署。"
        "该集团将把客户的业务重点与云、数据、应用和 AI 连接起来，覆盖从战略到托管服务的工作。",
    ),
    "Ai2 Releases Five Open Olmicro Models for Small-Scale AI Research": (
        "艾伦人工智能研究所发布五个开放的 Olmicro 模型，面向小规模 AI 研究",
        "艾伦人工智能研究所（Ai2）于 2026 年 11 月 30 日发布 Olmicro：一套五个完全开放的基础语言模型，"
        "参数量从 2.75 亿到 27 亿不等，并附带 1707 个中间检查点、训练数据、代码与评估结果。"
        "该套件专为用有限算力对现代语言模型进行可控研究而构建。",
    ),
    "Korea Fair Trade Commission Clarifies Merger Rules for AI Acqui-Hires": (
        "韩国公平交易委员会明确 AI 人才收购的合并申报规则",
        "韩国反垄断监管机构公平交易委员会（KFTC）于 2026 年 11 月 30 日实施《企业结合申报指南》修订案，"
        "明确涉及 AI 初创公司的人才收购（acqui-hire）何时必须申报合并审查。全球大型科技公司近期涉及 AI 初创企业的交易提供了直接背景。",
    ),
    "Google backtracks on controversial AI training policy": (
        "Google 撤回备受争议的 AI 训练政策",
        "此举此前受到消费者倡导团体的批评，并有一家律师事务所对 Google 的 AI 训练实践展开调查。",
    ),
    "Vijay Mehta, Chief AI Officer at Experian – Interview Series": (
        "Experian 首席 AI 官 Vijay Mehta 访谈",
        "Vijay Mehta 是 Experian（益博睿）的首席 AI 官，负责领导公司的 AI 战略，"
        "致力于把创新与可信数据、业务需求及负责任部署连接起来。他的经历涵盖工程、创新与全球分析，"
        "包括参与 Experian 的云和数据基础以及 Ascend 平台建设。Experian 是一家为消费者和企业提供服务的全球数据与技术公司。",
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

    print("[fix_0100_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
