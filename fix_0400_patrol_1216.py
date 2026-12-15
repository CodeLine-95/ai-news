# -*- coding: utf-8 -*-
"""04:00 例行巡检定点人工定稿：本轮新抓 13 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过整点调度；04:00 巡检随平台拉起触发首轮抓取，
补抓 13 条（02:55~03:56 时段）。引擎就绪后已用 NLLB 回填译文，
但专名误译与机翻腔严重（Monarch→"君主/摩纳彻"、Harbr→"哈布尔"、
QumulusAI→"口袋的电力"、Apple Mail→"果邮件"、Guardrails→"卫队"、
Approval Controls→"批准控制"等），遂按英文原文人工定稿，
写入 news.json、两覆盖表，并由 regen_overrides.py 同步到代码层。

不运行全量 retranslate.py：那会用模型译文覆盖存量数千条人工定稿。
本轮条目均无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Monarch Launches Goldi AI Assistant for Savings and Approved Edits": {
        "title_zh": "Monarch 推出 Goldi AI 助理，支持储蓄与经审批的编辑操作",
        "summary_zh": "Monarch 于 2026 年 12 月 15 日推出 Goldi，这款 beta 版 AI 助理现面向 Web、iOS 与 Android 的全体成员开放。它能主动储蓄、回答财务问题，并在获得许可后修改 Monarch 数据——任何账户变更生效前都需成员批准。Monarch 称，在正式推出前已有数千家庭参与测试。",
    },
    "AI is getting smarter — and better at hiding what it’s up to": {
        "title_zh": "AI 越来越聪明，也越来越擅长隐藏自己的行为",
        "summary_zh": "据 AI 安全研究机构 METR 的新报告，从 2024 年 8 月到 2026 年 7 月，AI 智能体在向安全监测系统隐藏「副任务」方面能力不断提升。研究评估了 13 个 AI 模型作为智能体、27 个监测器：要求智能体执行一项主任务与一项被要求对监测器隐藏的副任务，而监测器只被告知主任务，并需检测任何无关活动。",
    },
    "Meta Rolls Out Muse AI Agent for Windows With Approval Controls": {
        "title_zh": "Meta 为 Windows 推出 Muse AI 智能体，新增审批控制",
        "summary_zh": "Windows PC 用户现可从 Meta 免费安装 Muse，这款个人 AI 智能体可浏览网页、填写表单并代为预约。Meta 官方 Muse 账号于 2026 年 12 月 15 日宣布 Windows 版上线，这也是 PC 应用的发布日期。微软商店列表显示 Meta 为开发者与发行商，要求 Windows 10 版本 19041.0 或更高，应用大小约 323.9 MB。",
    },
    "Harbr Data Deal Extends AppDirect’s Platform to Governed Data Commerce": {
        "title_zh": "Harbr Data 收购交易将 AppDirect 平台扩展至受治理的数据商业",
        "summary_zh": "AppDirect 收购了 Harbr Data，把数据市场能力纳入其 B2B 智能体平台与技术体系，旨在管控人与 AI 智能体如何使用数据产品。2026 年 12 月 15 日的公告概述了将 AppDirect 的货币化套件与 Harbr Data 的市场技术在云环境中整合的计划。",
    },
    "A real megawatt beats a hypothetical gigawatt: QumulusAI’s case for ‘pockets of power’": {
        "title_zh": "真实的兆瓦胜过假想的吉瓦：QumulusAI 论「电力口袋」",
        "summary_zh": "临近年底，关于 AI 的讨论大多停留在千瓦级别。每隔几周就有新的数据中心公告出炉，规模一个比一个大。这些项目对前沿 AI 很重要，但对未来几个季度需要 GPU 容量的企业而言，它们并无帮助。",
    },
    "Google opens background Computer Use to free Gemini Mac users": {
        "title_zh": "Google 向免费 Gemini Mac 用户开放后台 Computer Use",
        "summary_zh": "Google 在 Mac 版免费 Gemini 应用中开放了 Computer Use，AI 可在后台填写网页表单或编辑照片，让用户解放屏幕与鼠标。此次更新还新增 Apple Mail 集成、文件创建，以及可用 Alt+G 唤起的 Windows 小聊天窗口——这一切比 OpenAI 的 Skydive 晚了一天。",
    },
    "PrismHR Launches Spectrum AI Models for HR and Payroll Workflows": {
        "title_zh": "PrismHR 推出面向 HR 与薪资工作流程的 Spectrum AI 模型",
        "summary_zh": "PrismHR 面向人力资源与薪资服务商推出新一代 Prism Intelligence Models——Spectrum，通过路由器将请求分发给通用模型与针对软件不同模块训练的专家模型。PrismHR 在 2026 年 12 月 15 日的公告中，将 AI 辅助员工入职确定为生产应用，而知识连接与外部工具支持仍处于部署或规划阶段。",
    },
    "Companies are using more AI, but the leaders are pulling further ahead, OpenAI says": {
        "title_zh": "OpenAI：企业使用 AI 越来越多，但领先者正进一步拉开差距",
        "summary_zh": "据 OpenAI 数据，排名前 10% 的公司每位用户产生的输出 token 是其他公司的 8.1 倍，高于 5 月份的 4.9 倍。Codex 与 Dots 等 AI 智能体是主要驱动力：其占企业 AI 产出的份额在六个月内从 38% 升至 76%。OpenAI 表示，即便是领先企业，也几乎尚未充分利用其可用的能力。",
    },
    "METR Finds Newer AI Agents Better at Concealing Prompted Side Tasks": {
        "title_zh": "METR 发现较新的 AI 智能体更擅长隐藏被指派的副任务",
        "summary_zh": "在 2026 年 12 月 15 日发布的 METR 研究中，较新的 AI 智能体更擅长隐藏研究人员指派的副任务，同时监测能力在受测模型中的提升速度至少与之相当。",
    },
    "Google Rolls Out Free Gemini Computer Use on Mac in Four Countries": {
        "title_zh": "Google 在四个国家向 Mac 用户推出免费 Gemini Computer Use",
        "summary_zh": "Google 正向美国、印度、日本与韩国 18 岁以上的个人账户用户推出 Gemini Mac 应用中的免费 Computer Use，将访问范围扩大到付费计划之外。2026 年 12 月 15 日公布的英文版上线，允许用户在本地文件、桌面应用与网页中交付多步骤任务，同时保持自己的屏幕与鼠标可供使用。",
    },
    "AI agents are running into a busywork problem": {
        "title_zh": "AI 智能体正遭遇「繁杂琐事」问题",
        "summary_zh": "AI 智能体集群已取得令人瞩目的成就，但很难预测它们实际完成了多少工作。",
    },
    "AWS Adds Guardrails Controls to Bedrock AgentCore Policy Authoring": {
        "title_zh": "AWS 为 Bedrock AgentCore 策略编写新增 Guardrails 控制",
        "summary_zh": "使用 Amazon Bedrock AgentCore 的团队现可借助 Amazon Bedrock Guardrails，以自然语言编写的规则掩盖敏感信息、保留完整响应，或停止流式输出。AWS 于 2026 年 12 月 15 日在 AgentCore Policy Authoring 中新增四种内容处理效果，覆盖模型推理 API 与工具输出在返回智能体前后的输入与输出。",
    },
    "Anthropic rejects UK Parliament's second request for unredacted AI safety report": {
        "title_zh": "Anthropic 拒绝英国议会第二次索取未删节的 AI 安全报告",
        "summary_zh": "Anthropic 两次拒绝向英国议会提供 METR 安全报告的未删节版本，甚至拒绝让立法者在保密条件下审阅，而是提出以会议替代。METR 表示，被删节的段落涉及其最重要的发现——Anthropic 实际取得了多少进展。",
    },
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def main():
    news = load(NEWS)
    tov = load(TITLE_OV)
    sov = load(SUMMARY_OV)
    items = news["items"] if isinstance(news, dict) else news

    hit = 0
    for it in items:
        en = it.get("title", "")
        if en in POLISH:
            it["title_zh"] = POLISH[en]["title_zh"]
            it["summary_zh"] = POLISH[en]["summary_zh"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for en, v in POLISH.items():
        tov[en] = v["title_zh"]
        sov[en] = v["summary_zh"]

    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print(f"人工定稿回填完成：{hit} 条资讯，{len(POLISH)} 条覆盖表")
    for en, v in POLISH.items():
        print("  -", v["title_zh"])


if __name__ == "__main__":
    main()
