# -*- coding: utf-8 -*-
"""2026-12-07 21:00 例行巡检：补跑本轮新增 6 条 NLLB 机翻硬伤人工定稿。

修复重点：Netwrix→"网路 rix"、G42→"格 42"、Peng Xiao→"小说"、
好莱→好莱坞、DreamWorks→DreamWorks/梦工厂、£146.8M→1.468 亿英镑等专名与金额误译。
流程：合并进 JSON 权威覆盖表 + 回填 data/news.json 当前条目。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "Netwrix shows security teams which sensitive data their AI agents can reach":
        "Netwrix 向安全团队展示其 AI 智能体可访问哪些敏感数据",
    "No more manual tuning: Hoid raises $7.8M to automate AI model optimization for non-Nvidia chips":
        "告别手动调优：Hoid 融资 780 万美元，为非 NVIDIA 芯片自动化 AI 模型优化",
    "GPTBots.ai Launches GWork to Govern Company-Wide Employee AI":
        "GPTBots.ai 推出 GWork，统一管理全公司员工的 AI 使用",
    "Welcome to the age of AI paranoia":
        "欢迎来到 AI 疑虑症时代",
    "G42 CEO Peng Xiao warns global AI rules will arrive too late to stop a major cybersecurity or biotech incident":
        "G42 首席执行官肖鹏警告：全球 AI 规则出台太晚，难以阻止重大网络安全或生物技术事件",
    "UK Government Becomes Early Buyer of British AI Inference Chips":
        "英国政府成为英国 AI 推理芯片的首批买家",
}

SUMMARY_FIX = {
    "Netwrix shows security teams which sensitive data their AI agents can reach":
        "身份与数据安全公司 Netwrix Corp. 今日宣布为其 Netwrix 1Secure 平台推出新的 AI 智能体安全能力。该功能旨在让中型组织的信息技术与安全团队统一查看运行在 30 多个平台上的 AI 智能体，以及每个智能体可访问的敏感数据。",
    "No more manual tuning: Hoid raises $7.8M to automate AI model optimization for non-Nvidia chips":
        "AI 模型优化初创公司 Hoid Inc. 表示，在今日完成 780 万美元种子轮融资后，开发者在选择用哪些芯片运行 AI 应用上将拥有更大余地。本轮由 Inovo 领投。",
    "GPTBots.ai Launches GWork to Govern Company-Wide Employee AI":
        "Aurora Mobile 于 2026 年 12 月 7 日宣布，其 GPTBots.ai 平台近期推出 GWork——一款面向全组织员工、而非少数早期采用者的企业 AI 工作空间。GWork 提供 SaaS 与私有部署两种形态，把研究、分析、文档生成、浏览器自动化及轻量开发整合在一起，同时让雇主掌控模型、权限、数据边界与支出。",
    "Welcome to the age of AI paranoia":
        "好莱坞越来越多地拥抱 AI，但许多人已明确表示不会支持任何使用机器生成素材的娱乐内容——这或许正是许多制片厂对何时使用这项技术讳莫如深的原因。而这种不透明正助长一种疑神疑鬼的文化，人们会在并没有 AI 的地方「看出」AI 的痕迹。上周，梦工厂为即将上映的动画电影《怪物史莱克 5》发布新预告。这段 10 秒片段展示了片中奇幻角色的新版设计，也让粉丝得以一窥麦克·迈尔斯与艾迪·墨菲的表演。",
    "G42 CEO Peng Xiao warns global AI rules will arrive too late to stop a major cybersecurity or biotech incident":
        "G42 首席执行官肖鹏（Peng Xiao）表示，没有可靠办法约束新一代自主 AI 系统，并警告网络安全或生物技术领域发生重大事件只是时间问题。与此同时，G42 正在阿联酋扩建数据中心基础设施，以帮助该国成为全球 AI 枢纽。",
    "UK Government Becomes Early Buyer of British AI Inference Chips":
        "英国政府已承诺投入 1.468 亿英镑，从 Fractile、OLIX 和 Lumai 采购 AI 硬件，成为英国推理系统的早期客户。这些合同在 2026 年 12 月 7 日发布的政府新闻稿中披露，将为耗资 7.5 亿英镑的 AI 研究资源超级计算机提供技术支持。政府称，这些合同背后的「先行市场承诺」（Advanced Market Commitment）属首创。",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("定稿并回填条目:", applied)
    print("覆盖表 titles/summaries:", len(titles), len(summaries))


if __name__ == "__main__":
    main()
