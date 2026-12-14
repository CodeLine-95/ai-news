# -*- coding: utf-8 -*-
"""01:59 例行巡检定点人工定稿：补抓 15 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过 01:00 整点调度；01:59 巡检触发 /api/refresh 补抓
15 条（01:00~04:00 时段，总数 2992->3007）。引擎就绪后已用 NLLB
回填译文，但专名误译与机翻腔严重（Perplexity->「迷性」、Apple->
「果」、Anthropic->「人类」、Instinct->「Google 本能」、Tokenomics->
「代币框架」等），遂按英文原文人工定稿，写入 news.json、
两覆盖表与代码层 manual_overrides.py（经 regen_overrides.py）。

15 条均无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

# 按 id 定稿，避免英文标题中的撇号/引号字符不匹配
BY_ID = {
    "84738908e4fe700b62bd441d529b0c36": {
        "title_zh": "Google 新 Gemini 智能体对标 Muse 与 Instinct",
        "summary_zh": "Google 正在向美国、加拿大、澳大利亚和韩国的用户推出新的 Gemini 智能体。",
    },
    "389fa1cd149a5edbd9c062e384fc5e92": {
        "title_zh": "Gemini AI 正进行一次类似 Muse 的智能体化改造",
        "summary_zh": "Google 正在对 Gemini 进行大幅改造，使其外观与功能更像 Meta Muse 这类热门 AI 智能体，此举带有几分追赶意味。虽然 Google 可以说今年早些时候凭令人印象深刻的 Gemini Spark 抢先于 Meta 推出 AI 智能体，但 Spark 最初被限制在 Google 的 AI Ultra 套餐内，也不像 Meta 免费的 Muse 那样引起轰动。Google 近期将 Spark 更名为「任务」并免费开放，如今正努力把 Gemini 定位为 AI 智能体领域的竞争者。",
    },
    "73e45a5a3a76a521f41030e8f30fe28e": {
        "title_zh": "免费的 Gemini Agent 今日开始在 Gemini 应用中推出",
        "summary_zh": "每家 AI 提供商都有几款聊天机器人可选，但智能体才是所谓「有用 AI」的下一个前沿。Meta 有 Muse，OpenAI 有 Dots，如今 Google 推出了 Gemini Agent。这款新的对话式、主动型助手从今天起在美国、加拿大、澳大利亚和韩国的 Gemini 应用中推出。对 Google 而言这算一次重做：它今年早些时候曾尝试推出名为 Spark 的智能体，但功能相当有限，几个月后被改名为 Gemini 应用中的「任务」。Google 表示聊天与任务最终会合并；如果你想让它做某件事，AI 会从文本中理解意图。预计 2026 年下半年推出的智能体产品将更强调跨应用与多步骤操作。",
    },
    "5191831283b6d1600c155187e4831c61": {
        "title_zh": "当 AI 模型不断进步，企业应该投资什么？",
        "summary_zh": "编者注：本文是 Nemotron Labs 博客系列的一部分，该系列探讨最新的开放模型、数据集与训练技术如何帮助企业在 NVIDIA 平台上构建专用 AI 系统与应用。每篇文章都强调如何用开放栈在生产中创造真实价值——从透明的研究副驾到可扩展的 AI 智能体。模型每隔几个月就在改进，为产品团队提供更好的构建基础。然而，能否运行更强大的模型取决于它如何适配公司自身的数据、任务与工作流。正因如此，随着模型越来越复杂、不断演进，公司的知识积累、评估体系与工作流成为最有价值的资产，用以在模型训练之后进一步提升准确率、降低成本。",
    },
    "83a66f8f5378440e640ae596b17314bf": {
        "title_zh": "Google 以 Gemini Agent 叫板 Meta 的 Muse",
        "summary_zh": "Gemini Agent 免费、运行于一条持续的对话线程中，并会在你开口之前主动提醒你——标志着传统聊天机器人时代的终结。",
    },
    "1af82c2cdf133f67a1f0bf621cf89b61": {
        "title_zh": "Gemini Live 开始推出并行任务与后台工作",
        "summary_zh": "Google 正在推出免费的 Gemini Live 升级，让 Android 与 iOS 用户能在一次语音对话中委派多个请求，并让助手在会话结束后继续完成。全球推送于 2026 年 12 月 14 日开始，支持 70 多种语言与方言。此次更新免去了每完成一个请求都要暂停等待的麻烦。",
    },
    "18e02ed2b1413a8dead36fae3fe50ffb": {
        "title_zh": "AWS 开源 Tokenomics 框架以控制 AI 智能体成本",
        "summary_zh": "AWS 开源了 Agent Tokenomics 框架——一个用于在 Amazon Bedrock AgentCore 上控制多智能体应用 token 成本的参考实现。",
    },
    "8586d87ddceaf0cc9e07838dd28c4ce5": {
        "title_zh": "ShopperAI 在 BRM 领投的最新一轮融资中筹集 900 万美元",
        "summary_zh": "ShopperAI 在 BRM 领投的一轮融资中筹得 900 万美元，使这家零售科技公司的累计融资额达到 1800 万美元。这家总部位于特拉维夫的初创公司于 2026 年 12 月 14 日宣布该轮融资，为一个 AI 系统提供新的资金支持——该系统能把现有的门店摄像头画面转化为缺货等执行问题的警报，无需新增硬件或传感器。",
    },
    "cac57e688ce48341eb0e267f35c31b5f": {
        "title_zh": "Anthropic 为 Claude Enterprise 推出 Auto 模型路由器测试版",
        "summary_zh": "Anthropic 于 2026 年 12 月 14 日为 Claude Enterprise 推出 Auto 模型路由器（Auto）测试版，可为每个新对话自动选择合适的 Claude 模型与投入级别。管理员可在统一的 Claude 体验（融合聊天与 Cowork）中，为整个组织或指定自定义角色启用该功能。单一默认模型可能限制那些需要更强系统的员工，而过于宽泛的访问又可能让简单任务消耗过多模型容量。",
    },
    "9cd9a2d51cab79d3f7788ed6d64390c0": {
        "title_zh": "Apple CEO John Ternus 称他「每天多次」使用 AI，不只限于 Siri",
        "summary_zh": "在 John Ternus 看来，Apple 在 AI 上并非「被动」，只是不想「为技术而发布技术」。Apple 的 AI 功能推出缓慢，是这位新 CEO 今年早些时候接替 Tim Cook 时面临的最大难题之一，因为公司仍落后于 Google、Microsoft 和 OpenAI 等对手。不过在 OMR 播客访谈中，Ternus 为 Apple 的 AI 策略辩护，表示希望公司的设备能兼容各种 AI 工具，即便工具来自其他公司。以下是 Ternus 关于 Apple AI 的说法，以及 Apple 如何处理 AI 相关风险。",
    },
    "6eb31ee7210d6ea15c89ceb8547a77c0": {
        "title_zh": "Google 开始在四个国家免费推出 Gemini 智能体",
        "summary_zh": "Google 于 2026 年 12 月 14 日开始免费、分阶段推出新的 Gemini 智能体，将 Google 应用与网络中的时效性更新和任务整合进一条连续的对话中。在随后几天，美国、加拿大、澳大利亚和韩国的合资格用户可在 Android、iOS、Web、macOS 和 Windows 上逐步获得该功能。Google 表示计划于 2027 年初扩展到更多国家。",
    },
    "e8266d29e87f84e0f5e5291ad0316be7": {
        "title_zh": "AI 不会取代财务顾问，而会提高他们的门槛",
        "summary_zh": "AI 是否会取代财务顾问这一问题，忽略了这份工作的大部分并不在建议本身。顾问要帮助客户基于对自身情况的清晰理解做出决策，还要处理每次会议前后的行政事务。这些职责支撑着客户关系，但并不都需要顾问亲自判断。这一区别很重要。",
    },
    "caa2b94f7b5ab819d414eef1e60c157d": {
        "title_zh": "Perplexity 在 350 亿美元估值融资轮获 NVIDIA 重磅支持",
        "summary_zh": "联合创始人兼 CEO Aravind Srinivas 在 2026 年 12 月 14 日的年终更新中表示，Perplexity 上一轮融资以 350 亿美元估值完成，并获得 NVIDIA 的大力支持。营收同比增长 4.5 倍，现金消耗下降 47%，融资披露与公司运营轨迹改善的报告相呼应。Srinivas 还表示，毛利率提升了 19 个百分点，目前超过一半的营收来自按用量计费。",
    },
    "cc25f4b69151312076c655db1d79274f": {
        "title_zh": "语音智能体应该记住什么？企业级对话记忆、成本与升级",
        "summary_zh": "企业客户通常不会只打一次电话。他们往往先致电下单，随后又回电修改订单；出现问题时再次致电也很常见。虽然每次通话都为语音智能体提供了改进机会，但也可能迫使来电者从头再来。精明的消费者期望技术能节省时间、加快与企业的互动。",
    },
    "384a148c8c3442b98262c39d33d9f2ed": {
        "title_zh": "OpenAI 与 NORAD 为「NORAD 追踪圣诞老人」增添更多节日魔力",
        "summary_zh": "在 ChatGPT 中探索 OpenAI 与 NORAD 带来的三项节日活动：设计精灵装扮、把玩具创意变成涂色页，或创作一个节日故事。",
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
        v = BY_ID.get(it.get("id"))
        if not v:
            continue
        en = (it.get("title") or "").strip()
        it["title_zh"] = v["title_zh"]
        it["summary_zh"] = v["summary_zh"]
        it["translated"] = True
        it["method"] = "manual"
        tov[en] = v["title_zh"]
        sov[en] = v["summary_zh"]
        hit += 1

    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print(f"人工定稿回填完成：{hit} 条资讯，覆盖表 {len(tov)} 条标题")
    for v in BY_ID.values():
        print("  -", v["title_zh"])


if __name__ == "__main__":
    main()
