# -*- coding: utf-8 -*-
"""2026-12-10 00:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

主要问题：专名误译（LogicMonitor→逻辑监测器、Astronomer→天文学家、
Curium→库里უმ混入格鲁吉亚字母、Helium Ventures→利姆风险、Dun & Bradstreet→
丹&布拉德斯特雷、Vinci→芬奇、Keychain Edge→关键链边缘、Minds→心智）、
术语误译（valuation cap→估值值、seed→种子、SAFE→预先货币、Airflow→空中流、
Supermicro→超级微型）及病句。逐条定稿后写覆盖表并回写 news.json、重生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "LogicMonitor Buys Openlayer to Track How AI Agents Behave in Production": {
        "title": "LogicMonitor 收购 Openlayer，追踪 AI 智能体在生产环境中的行为",
        "summary": "LogicMonitor 计划将 Openlayer 的评估与生产追踪数据同服务健康数据打通。收购已于 12 月 4 日完成，但尚未公布整合时间表。",
    },
    "Minds Raises US$5M Seed at US$88.88M Valuation Cap to Scale AI Agents": {
        "title": "Minds 以 8888 万美元估值上限完成 500 万美元种子轮，扩展 AI 智能体",
        "summary": "Animoca Brands 旗下的 Minds 已完成 500 万美元融资，用于扩展一个可在消息应用内运行、并允许用户把智能体迁移到其他服务的个人 AI 智能体平台。Animoca Brands 于 2026 年 12 月 9 日宣布这笔种子融资，采用投前 SAFE 结构，估值上限为 8888 万美元，在未来合格融资时可转换为 Animoca Minds Limited 的普通股。",
    },
    "Astronomer Adds Managed Checkpoints for Long-Running AI Jobs": {
        "title": "Astronomer 为长时间运行的 AI 任务新增托管检查点",
        "summary": "Astro 可将检查点数据以及已完成的模型或工具输出转移到托管存储，让被中断的 Airflow 任务有处可恢复。",
    },
    "Vinci Brings Its Physics Solver to an On-Premises Supermicro Server": {
        "title": "Vinci 将其物理求解器部署到本地 Supermicro 服务器",
        "summary": "一套预配置的八 GPU 系统让硬件团队无需把设计文件搬到云端，即可运行热力与应力仿真。",
    },
    "AI Is Changing Cybersecurity Jobs Faster Than Headcount, ISC2 Finds": {
        "title": "ISC2 调查：AI 改变网络安全岗位的速度快于人员编制变化",
        "summary": "招聘经理更可能报告团队规模稳定、但岗位职责在变化，而非因 AI 裁员。同一调查还指出，核查 AI 输出的负担正在加重。",
    },
    "MoEngage Adds OpenSharing and CustomerLake to Databricks Integration": {
        "title": "MoEngage 为 Databricks 集成新增 OpenSharing 与 CustomerLake 支持",
        "summary": "MoEngage 扩展了与 Databricks 的集成，原生支持 OpenSharing 与 CustomerLake，让营销人员能在受治理的客户数据与跨渠道营销活动之间建立双向连接。公司在 2026 年 12 月 9 日的公告中表示，Merlin AI 智能体可利用由此形成的客户上下文进行个性化、决策与旅程编排，而活动及产品互动数据则会回写至 Databricks。营销人员有两种方式激活 Databricks 数据。",
    },
    "Helium Ventures Buys Leen’s Unified API Business for Security Data": {
        "title": "Helium Ventures 收购 Leen 面向安全数据的统一 API 业务",
        "summary": "这家 AI 原生控股公司于 2026 年 12 月 9 日宣布，Helium Ventures 已收购 Leen, Inc. 的统一 API 业务，包括 Leen 平台、OnRamp 与 Iris。现有客户将继续按现有协议使用相同的集成、API 与支持渠道，无需采取任何行动。此次收购让 Helium 获得一项围绕安全软件开发中重复性环节构建的业务：把供应商的产品连接到其客户使用的每一个工具。",
    },
    "Dun & Bradstreet Puts Hoovers Data Inside Gemini Sales Workflows": {
        "title": "邓白氏将 Hoovers 数据接入 Gemini 销售工作流",
        "summary": "销售、营销与营收团队现在可通过 Google Cloud 的 Gemini 智能体，借助邓白氏（Dun & Bradstreet）的商业信息调研潜在客户、制定客户计划并准备电话沟通。邓白氏于 2026 年 12 月 9 日宣布推出 D&B Growth 插件，即刻可通过 Google Cloud Marketplace 获取；购买需要私有报价，客户须联系公司获取定制价格与条款。",
    },
    "Tapstitch Raises $42M Series A to Invest in AI and Global Infrastructure": {
        "title": "Tapstitch 完成 4200 万美元 A 轮融资，投向 AI 与全球基础设施",
        "summary": "Tapstitch 完成 4200 万美元 A 轮融资，用于投资 AI、数据智能与软件，同时扩展其全球基础设施与战略企业合作。公司于 2026 年 12 月 9 日宣布本轮融资，并披露了一项公司自报的里程碑——上线仅两年多，年化收入已超过 1.5 亿美元。这是一项年化口径数据，并非某个完整财年的实际收入。",
    },
    "Iru launches Agent Loops to run agentic workflows for IT, security and compliance teams": {
        "title": "Iru 推出 Agent Loops，为 IT、安全与合规团队运行智能体工作流",
        "summary": "设备与身份安全平台公司 Iru Inc. 今日宣布推出 Agent Loops——一项新的智能体工作流产品，可朝着由信息技术、安全与合规团队设定的目标推进工作。",
    },
    "Curium Raises $9 Million to Help Brands Show Up in AI Search": {
        "title": "Curium 融资 900 万美元，帮助品牌在 AI 搜索中获得曝光",
        "summary": "Curium 的种子轮融资支持一个平台，该平台把品牌在 AI 搜索可见性上的缺口转化为可供品牌测试的内容改动。",
    },
    "Keychain Edge Turns Email Threads Into a Sales Pipeline for Manufacturers": {
        "title": "Keychain Edge 把邮件往来转化为制造商的销售线索管道",
        "summary": "Keychain Edge 将邮件对话与其网络中的品牌和零售商关联起来，并提示制造商应当跟进哪些事项。",
    },
    "Iru Agent Loops Put IT Workflow Changes Up for Review": {
        "title": "Iru Agent Loops 将 IT 工作流变更纳入审核",
        "summary": "Iru Agent Loops 目前处于早期访问阶段，管理员会在初始工作流及拟议修改上线前先行审核。",
    },
    "AI Agents Are Failing at Enterprise Work: We Can Fix It": {
        "title": "AI 智能体在企业工作中屡屡碰壁：我们如何破局",
        "summary": "企业正争相部署 AI 智能体，但企业工作依然难以自动化。智能体可能在演示中给出令人印象深刻的答案，却仍无法满足日常运营对精确性、一致性、管控与经济性的要求。衡量进展的标准，是智能体能否可靠完成业务工作、以及这些工作在损益表（P&L）上创造的价值。供应链让这一挑战尤为突出。",
    },
    "A landmark report forecast AI doom by 2030. We checked if it’s on track": {
        "title": "一份里程碑式报告曾预言 AI 将在 2030 年带来末日，我们核查了它是否正在应验",
        "summary": "2025 年 4 月，一家名为 AI Futures Project 的非营利研究机构发布了一份颇具影响力的报告《AI 2027》，试图极其详细地预测此后数月乃至数年 AI 可能如何发展。其首席作者 Daniel Kokotajlo 曾是 OpenAI 研究员，他此前在 2021 年发布的预测文章《What 2026 Looks Like》早在 ChatGPT 问世之前就预见了聊天机器人与 AI 智能体的兴起。《AI 2027》以叙事体写成，围绕一家虚构的美国前沿实验室 OpenBrain——它是 Anthropic、OpenAI 与 Google DeepMind 的混合体——以及其虚构的中国竞争对手 DeepCent 展开。",
    },
    "We’re co-designing an AI research assistant for policymakers.": {
        "title": "我们正与决策者共同设计一款 AI 研究助理",
        "summary": "Google 正在共同设计 Policy Compass——一款帮助决策者在南非测试政策草案的 AI 助理。了解更多详情。",
    },
    "Startup AgentPhone raises $4.5M to fix up AI agents with their own phone numbers": {
        "title": "初创公司 AgentPhone 融资 450 万美元，让 AI 智能体拥有自己的电话号码",
        "summary": "如今，自主 AI 智能体几乎可以毫无障碍地替用户处理客户投诉、谈判交易和预订航班。但只要让它们拿起电话拨号，事情就会突然崩溃——因为它们没有可用于拨出的号码。总部位于旧金山的 AgentPhone Inc. 由此登场。",
    },
    "AgentPhone Raises $4.5 Million to Give AI Agents Their Own Phone Numbers": {
        "title": "AgentPhone 融资 450 万美元，为 AI 智能体配备专属电话号码",
        "summary": "AgentPhone 的种子轮融资押注这样一个判断：AI 智能体需要的是一个与经过验证的发送方绑定的持久电话号码，而不只是拨打电话的能力。",
    },
    "Noble Machines Opens Early-Access Preorders for Next-Generation Moby": {
        "title": "Noble Machines 开放下一代 Moby 的早期体验预订",
        "summary": "Noble Machines 于 2026 年 12 月 9 日开放下一代 Moby 的早期体验预订。这款通用机器人面向建筑、物流与制造场景，客户交付计划于 2027 年第二季度进行，而非即刻发货。Noble 称 Moby 是其首款可商业购买的机器人。此次发布将硬件与一个开放软件平台结合，旨在让任务变更不再过度依赖定制编程。",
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
        print("[fix_0000_1210] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    # 回写 news.json
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    for it in data["items"]:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_0000_1210] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
