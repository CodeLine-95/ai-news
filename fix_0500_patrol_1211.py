# -*- coding: utf-8 -*-
"""2026-12-11 05:00 例行巡检：定稿本轮新增 11 条资讯的 NLLB 机翻硬伤。

本轮 04:00~04:55 整点抓取新增 11 条英文资讯（含 2 条 12-10 回补），
逐条核对英文原文后定稿。典型硬伤：
  - Anthropic→「人文」、Amazon Bedrock→「Amazon 床智能体 Core」
  - Bloomberg→「博社」（漏字）、Artificial Analysis→「人工分析」（机构名误译）
  - TollBit / Gojiberry / Gastro Health 等品牌名音译失真
  - 「比 36% 便宜」「超过 15,000 个集成」等语序生硬、quantifier 错位
  - 2 条 OpenAI 回补（澳大利亚隐私 / 分子结构）机翻语序生硬

定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

# key 为英文原标题（从数据文件读取），value 为人工定稿译文
FINAL_BY_ID = {
    "f937f27f": {
        "title": "Google 发布 Gemini Transcribe 1 与 Gemini Transcribe Live 1，价格更低、错误更少",
        "summary": "Google 发布 Gemini Transcribe 1 和 Gemini Transcribe Live 1 两款语音识别模型，比前代更快、更准确，价格最高降低 36%。其中实时版在 Artificial Analysis 的流式语音基准中排名第三，词错误率降至 2.58%。",
    },
    "5ab9b37b": {
        "title": "Anthropic 正式在 150 多个国家上线 Claude Duet，取消等待名单",
        "summary": "Anthropic 取消其主动式 AI 工作智能体 Claude Duet 的等待名单，并在 150 多个国家推出。该应用运行在 Claude Opus 5.5 上，内置云浏览器，可连接超过 15,000 项集成。目前欧洲经济区、英国和瑞士的用户暂时仍无法使用。",
    },
    "7c37aa57": {
        "title": "英伟达丑闻正在重塑这家芯片制造商的商业模式",
        "summary": "黄仁勋告诉美国立法者，英伟达将停止向部分客户直接出售先进 AI 系统，此举让英伟达得以对这些客户的运营获得前所未有的监督权。",
    },
    "cd9d74f8": {
        "title": "TollBit 让 AI 智能体能在 1 万多个智能体网站上完成任务",
        "summary": "TollBit 升级了其智能体网站（Agent Sites），使 AI 智能体能在超过 10,000 个网站的独立版本上替客户完成任务，而人类用户看到的页面保持不变。2026 年 12 月 10 日的公告将该网络从「可供机器人读取的内容」扩展到操作与交易环节，由各网站所有者决定智能体可以使用哪些功能以及是否收费。该网络覆盖出版商、汽车制造商和航空公司。",
    },
    "149688a8": {
        "title": "亚马逊计划推出搭载更主动 Alexa 的移动 AI 设备",
        "summary": "据彭博社 2026 年 12 月 10 日报道（由 Ars Technica 转载），亚马逊计划于 2027 年进军移动 AI 设备，消息援引亚马逊设备主管 Panos Panay 在其 Power On 播客上的言论。该计划将把 Alexa 的推理与任务执行能力延伸到用户的口袋中，但 Panay 未说明涉及哪些具体硬件。",
    },
    "b7bc9527": {
        "title": "Anthropic 结束 Claude Duet 研究预览并取消等待名单",
        "summary": "Claude Duet 已结束研究预览并取消等待名单，符合条件的 Pro、Max、Ultra 和 Team 订阅者现可使用这款 Anthropic 智能体——它能检查已连接的应用并主动开始工作，无需用户下达指令。Anthropic 于 2026 年 12 月 10 日宣布，这款独立应用已登陆 iOS、Android、Mac 和网页端。",
    },
    "5bda3bf9": {
        "title": "Gastro Health 在 150 个美国地点部署 OpenEvidence",
        "summary": "Gastro Health 通过企业部署，向其在美国 150 个地点的所有医疗服务提供者开放 OpenEvidence，让临床医生可以用自然语言提出复杂临床问题，并获得有同行评审文献与临床指南引用支撑的答案。OpenEvidence 与 Gastro Health 于 2026 年 12 月 10 日宣布合作，更深入地融入 Gastro Health 临床系统仍在探索之中。",
    },
    "75d5e9f4": {
        "title": "Gojiberry 完成 400 万美元融资，在美国扩展其 AI 销售智能体",
        "summary": "Gojiberry 构建了一款帮助销售团队寻找下一个客户的 AI 智能体，随后又让这款智能体去为自己寻找客户。这家总部位于巴黎的初创公司现已完成 400 万美元种子轮融资，用于在美国扩张——其 4,000 多家客户中约 55% 位于美国。Gojiberry 称，公司在最初 12 个月内实现了 500 万美元的年度经常性收入（ARR）。Y Combinator、Rebel Fund、Amino Capital、TRAC 和 MA7 Ventures 参与了本轮融资。",
    },
    "81a14bc8": {
        "title": "AWS 为 Amazon Bedrock AgentCore 新增持续性故障追踪",
        "summary": "使用 Amazon Bedrock AgentCore 的团队现在可以按稳定的名称和 ID 追踪反复出现的智能体故障，而无需手动匹配由各评估批次独立生成的类别。AWS 于 2026 年 12 月 10 日宣布推出持续性洞察功能，上线时该功能不额外收费；生成这些洞察的故障分析评估按 AgentCore Evaluations 用量计费。该功能位于 AgentCore 的优化工具中，会消耗评估输出。",
    },
    # 12-10 回补 2 条（本轮抓取时以英文原文入库，机翻语序生硬）：
    "ba319ed3": {
        "title": "面向澳大利亚用户的补充隐私信息",
        "summary": "了解 OpenAI 的计算机程序可能会使用哪些个人信息，以便为澳大利亚用户管理账户并提供个性化服务。",
    },
    "35b2e1ca": {
        "title": "用 AI 重建分子结构",
        "summary": "OpenAI 与 Ligo Biosciences 构建了 CryoAnalysisBench，用 100 项冷冻电镜（cryo-EM）任务测试 AI。GPT-6.2 Astra 在部分较简单的分子结构上取得了与专家相当的结果。",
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
        iid = it.get("id", "")[:8]
        if iid not in FINAL_BY_ID:
            continue
        eng = it.get("title", "")
        f = FINAL_BY_ID[iid]
        it["title_zh"] = f["title"]
        it["summary_zh"] = f["summary"]
        it["translated"] = True
        it["method"] = "manual"
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]
        hit += 1
        print("  定稿 %s | %s" % (iid, f["title"]))

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL_BY_ID)))


if __name__ == "__main__":
    main()
