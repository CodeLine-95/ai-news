# -*- coding: utf-8 -*-
"""2026-12-09 23:00 例行巡检：定稿本轮 12 条新增资讯的 NLLB 机翻硬伤。

主要问题：专名误译（LatentWorlds→拉登特世界、PayPal→支付宝、Gemini→双子、
Zeni→尼、Northzone→北区）、术语误译（seed round→种子、tool calls→工具通话、
month-end close→月底关闭、final sign-off→最终签署、Model Context Protocol→模型语境协议）
及大量病句。逐条定稿后写覆盖表并回写 news.json、重生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Zeni Opens Its AI Accounting Agents to Other Firms": {
        "title": "Zeni 向其他会计师事务所开放其 AI 会计智能体",
        "summary": "Zeni 正将其自有月末结账流程背后的 AI 智能体开放给其他会计师事务所，由事务所保留最终审批权。",
    },
    "Autonomous Transport in 2027: Defined Routes Will Drive the Next Wave of Deployment": {
        "title": "2027 年自动驾驶：限定路线将推动下一波部署",
        "summary": "车辆在一条路线上可以无人驾驶，在另一条路线上却可能完全不适用。差异可能来自天气、道路设计、速度，或车辆无法继续行驶时可获得的支援。这些边界决定了真实交通服务的形态。到 2027 年，自动驾驶将通过审慎扩展这些服务而向前推进。",
    },
    "PayPal MCP Gateway Handles 3.6M Tool Calls Across Nearly 200 Servers": {
        "title": "PayPal MCP 网关在近 200 台服务器上处理 360 万次工具调用",
        "summary": "PayPal 构建了一个企业级模型上下文协议（MCP）网关，连接近 200 台服务器和 3,318 个工具。该网关集中管理连接、身份、授权与发现，同时保留调用方权限。一键安装简化了客户端集成，语义搜索则减少了暴露给 AI 模型的工具定义。",
    },
    "AI Is Everywhere in Advertising. Proof That It Works Is Much Rarer.": {
        "title": "AI 在广告业无处不在，但证明其有效的证据却罕见得多",
        "summary": "只要花足够时间开发面向广告主的 AI 产品，你就会看到一个模式：平台增加功能，预算随之跟进，采用数字上升，但成效未必如此。去年，91% 的营销人员表示正在积极使用 AI，高于前一年的 63%；同期，能够证明投资回报率（ROI）的比例却从 49% 降至 41%。过去几年，我一直在开发服务超过 150 万广告主的 AI 广告产品。",
    },
    "Fraud prevention as a catalyst for growth": {
        "title": "将反欺诈作为增长催化剂",
        "summary": "在融资平台 Fundwell，该机构希望超越放贷业务，建立一套完整的数字与金融工具，帮助企业更高效地管理资金。然而它一直难以扩大规模：新申请人必须经历繁琐的文件上传流程，导致许多人放弃注册或需要长时间跟进，且信息很容易被伪造。为应对这些挑战，Fundwell 采用了对经过验证的财务数据的直接访问。结果，其移动应用的完成率从 53% 提升至 83%。在当今环境下，尤其是随着 AI 智能体的兴起，企业需要快速评估客户的合法性。随着欺诈规模扩大，机构需要更早地预防，而让合法客户顺畅完成入驻才是成功之道。",
    },
    "Io.net Reports Network Earnings Milestone as Inference Demand Grows": {
        "title": "推理需求增长之际，io.net 网络收益创里程碑",
        "summary": "io.net 在 2026 年 12 月 9 日的公告中称，客户购买 GPU 算力带来的累计网络收益已达 3,010 万美元。该指标衡量的是市场使用量，而非公司利润或向供应商付款后留存的收入。2026 年 10 月网络收益达 113 万美元，较 8 月增长 34%、较 9 月增长 24%；同期通过 OpenRouter 的峰值日推理量从 2026 年 6 月的约 40 亿 token 增至 10 月的约 200 亿 token。",
    },
    "Google is rolling out its Gemini AI agent for work": {
        "title": "Google 开始向其工作场景推出 Gemini AI 智能体",
        "summary": "Google 现正全球推出 Gemini 智能体——一款面向工作的 AI 智能体，可在 Google Workspace 产品及 Slack 等互联服务中完成任务；公司还宣布用户将能为个人或团队创建专用的「Minis」AI 智能体。Gemini 智能体运行在云端，这意味着你可以在一台设备上交办任务，在另一台设备上查看结果。由于它连接到你的 Google Workspace，可以从电子邮件、文档和日历等信息中提取内容，以完成任务并帮助你保持条理。",
    },
    "Google unleashes Gemini agent to transform the way people get work done": {
        "title": "Google 推出 Gemini 智能体，改变人们完成工作的方式",
        "summary": "Google 正在兑现其承诺：两个月前宣布的备受期待的 Gemini 智能体工具现已全球上线，将改变企业的运作方式。Gemini 智能体现已面向全球 Google 客户开放。",
    },
    "Stibo Systems’ Upload Anything and Content Optimizer Agents Go Live": {
        "title": "Stibo Systems 的「Upload Anything」与「Content Optimizer」智能体正式上线",
        "summary": "零售商、批发商和分销商现在可以利用 AI 将供应商文件映射到 Stibo Systems 的 STEP 平台，品牌商和制造商则可以针对不同渠道和 AI 助手生成定制化的产品文案。Stibo Systems 在 2026 年 12 月 9 日发布的新闻稿中表示，「Upload Anything」和「Content Optimizer」已在 AgentWorkx 上线并提供全面支持，两者都仅基于 STEP 中受治理的数据运行。",
    },
    "LatentWorlds Secures $31M Seed to Expand Physical AI Data Tools": {
        "title": "LatentWorlds 完成 3,100 万美元种子轮融资，扩展实体 AI 数据工具",
        "summary": "LatentWorlds 于 2026 年 12 月 9 日宣布，已完成由 Northzone 领投的 3,100 万美元种子轮融资，用于为实体 AI 构建数据基础设施。这轮超额认购的融资将用于全球部署、产品开发和团队扩张，公司计划于 2027 年设立旧金山办公室。其他投资方包括 DST Global、前 Tesla 世界模型负责人 Vasu Sharma 以及前 Google DeepMind 产品负责人 Mehdi Ghissasi。",
    },
    "Google Expands Gemini Agent Globally Ahead of OpenAI Model Preview": {
        "title": "在 OpenAI 模型预览之前，Google 将 Gemini 智能体推向全球",
        "summary": "Axios 于 2026 年 12 月 9 日报道，Google 的 Gemini 商务智能体正在走向全球，OpenAI 的模型则计划于下周进入预览。这些模型将与 Google 的 Gemini 模型和 Anthropic 的 Claude 一同成为可选项，使 Google 即使在竞争对手提供底层智能的情况下，也能协调商业工作流。包含多个步骤的任务在云端运行，即使员工的笔记本电脑合上也会继续执行。",
    },
    "Google Begins Phased Global Rollout of Gemini Agent for Work": {
        "title": "Google 开始分阶段全球推出面向工作的 Gemini 智能体",
        "summary": "Google Cloud 于 2026 年 12 月 9 日开始分阶段全球推出其 Gemini 智能体，为企业提供一种跨 Google Workspace 及互联服务交办多步骤工作的方式。用户可以指定目标结果，让智能体自行协调步骤，并利用业务上下文、持久记忆以及可用于研究、分析、编程和媒体工作的可复用技能。",
    },
}


def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_2300_1209] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        vals = FINAL.get(it.get("title"))
        if not vals:
            continue
        it["title_zh"] = vals["title"]
        it["summary_zh"] = vals["summary"]
        it["translated"] = True
        it["method"] = "manual_patrol_2300_1209"
        hit += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_2300_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
