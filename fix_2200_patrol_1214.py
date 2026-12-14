# -*- coding: utf-8 -*-
"""22:00 例行巡检定点人工定稿：本轮补抓 7 条资讯的 NLLB 直译硬伤修复。

沙箱休眠后平台 22:00 拉起服务，21:00 整点调度错过；/api/refresh 补抓
7 条（20:05~22:00）。首轮 cycle 引擎就绪后已用 NLLB 回填译文，但专名
误译严重（One Stop Systems→“一站式系统”、Shanghai Electric→“上海 AI
电气公司”、outside-counsel→“外议员”、DeepSeek→“深度搜索”等），遂按
英文原文人工定稿，写入 news.json、两覆盖表与代码层 manual_overrides.py。

7 条均无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "AI agents now run more than half of shell commands on enterprise endpoints, Bloom finds": {
        "title_zh": "Bloom 发现：AI 智能体现已执行企业终端上超过一半的 shell 命令",
        "summary_zh": "端点安全初创公司 Bloom Security Inc. 今日发布的一份新报告发现，AI 智能体现在所保护的端点上执行的全部 shell 命令中，已占到一半以上。",
    },
    "One Stop Systems Buys Novi Space for Onboard AI and Satellite Missions": {
        "title_zh": "One Stop Systems 收购 Novi Space，拓展机载 AI 与卫星任务",
        "summary_zh": "One Stop Systems 收购了 Novi Space，将其坚固型边缘计算业务拓展至机载 AI 处理与一体化卫星任务。公司在 2026 年 12 月 14 日的公告中称，基础收购价为 3200 万美元（交割前调整），另有最高 1800 万美元的附加付款与 Novi 截至 2029 年的业绩挂钩。同日提交的证券文件显示，并购随协议同步完成，Novi 成为 OSS 的全资子公司。",
    },
    "DeepSeek Releases V4.1-Flash-1214 with Computer Use Support": {
        "title_zh": "DeepSeek 发布 V4.1-Flash-1214，支持计算机操作",
        "summary_zh": "DeepSeek 已在网页服务、App 与 API 上线 DeepSeek-V4.1-Flash-1214，并称该模型在用户授权后可通过兼容的智能体框架操作桌面应用。此次 2026 年 12 月 14 日的更新保留了 deepseek-flash 模型 ID、调用方式与定价，现有 API 用户无需更改接入即可用上新检查点。这项名为「Computer Use」的桌面功能在模型与本地客户端之间建立了一个交互闭环。",
    },
    "Harvey Integrates PERSUIT’s Persi for Outside-Counsel Work": {
        "title_zh": "Harvey 集成 PERSUIT 的 Persi，处理外部律师业务",
        "summary_zh": "PERSUIT 的 Persi AI 智能体现在已接入 Harvey，为企业内部法务团队提供统一工作区，用于案件范围界定、成本分析与外部律师聘请请求。Harvey 与 PERSUIT 于 2026 年 12 月 14 日宣布的这项合作还涵盖提案、支出与发票。使用 Harvey 的律所也将获得 PERSUIT 的市场定价数据，使合作双方可基于同一基准开展工作。能否使用取决于用户所在机构是否采用 PERSUIT。",
    },
    "Why Developers Try an AI SQL Assistant Once and Never Come Back": {
        "title_zh": "为什么开发者试用一次 AI SQL 助手后就再也不用了",
        "summary_zh": "AI 能在几秒内生成一条查询语句。它看起来可能正确，却引用了根本不存在的列，或返回与开发者实际需求几乎无关的结果。对于首次尝试 AI 驱动 SQL 助手的人来说，初次体验很少以模型生成 SQL 的速度来评判，而是以「在 SQL 变得可信之前还剩多少活要做」来评判。对于包括我们在内的、打造 AI 数据库工具的公司而言，这是一个令人不安的现实。",
    },
    "AI Data Center Transformer Prototype Takes Shape at Shanghai Electric": {
        "title_zh": "上海电气 AI 数据中心固态变压器原型初具雏形",
        "summary_zh": "上海电气正在为 AI 数据中心研发固态变压器，将其作为更广泛的设备与系统集成业务的核心，一款专用原型预计将在近期亮相。上海电气于 2026 年 12 月 14 日发布的公告称，相关工作仍在开发中，未给出原型机或商业化的明确时间表。该项目隶属于公司的输配电集团。",
    },
    "AI Agents Are Handling People’s Money—What if They Make Mistakes?": {
        "title_zh": "AI 智能体正在替人打理钱财——万一出错怎么办？",
        "summary_zh": "在去年 10 月摩根大通的财报电话会议上，CEO 杰米·戴蒙表示公司正采取措施，打击未经授权访问客户账户的「流氓」AI 智能体。此举引发其他银行与金融机构接连发布声明和更新政策。这些措施针对的是代表用户采取行动的 AI 智能体——在某些情况下，它们甚至会访问用户的银行账户。Oscilar 首席产品官 Saurabh Bajaj 表示：「银行业中的智能体已经成为现实。银行和支付公司正在决定，是否应允许智能体开户、登录或付款。问题在于，它们往往不知道对方是智能体，因为它看起来就像又一个普通人。」Oscilar 是一家位于帕洛阿尔托的初创公司，为银行与金融机构提供智能体风险管理服务。",
    },
    # 02x refresh 触发的补抓周期随后入库的 3 条（MIT News AI 恢复 + 22:00 抓取）：
    "Huskeys launches Alignment CAPTCHA to stop AI agents from breaking website policies": {
        "title_zh": "Huskeys 推出 Alignment CAPTCHA，阻止 AI 智能体违反网站政策",
        "summary_zh": "边缘安全初创公司 Huskeys Security Ltd. 今日推出 Alignment CAPTCHA——一项正在申请专利的技术，部署于其平台，旨在阻止第三方 AI 智能体采取违反网站政策的行动。与传统的验证码相反，这项新挑战设计为只由 AI 智能体来完成。",
    },
    "Huskeys Wants Websites to Set Ground Rules for AI Agents": {
        "title_zh": "Huskeys 希望网站为 AI 智能体设定行为准则",
        "summary_zh": "一个能比较航班的 AI 助理很有用，而一个会勾选「声明行李内容」复选框的 AI 助理，做的事情则截然不同。这两个动作可能发生在同一次预订流程中，代表同一位已登录的旅客。对航空公司而言，这种区分很重要——即便在助理看来，那只是页面上的两个常规步骤。Huskeys 推出了 Alignment CAPTCHA，这项功能让网站可以针对 AI 智能体的不同操作执行不同的规则。",
    },
    "AI Research Assistants in 2027: Universities Will Demand Results They Can Reproduce": {
        "title_zh": "2027 年的 AI 研究助理：大学将要求结果可复现",
        "summary_zh": "研究助理给出一份带有参考文献的精致答案。研究者顺着其中一条引用追查，却发现所引用的方法用了不同的数据集、不同的预处理步骤或不同的实验设置。答案来得很快，但要弄清它究竟意味着什么，却要耗掉整个下午。2027 年的研究型 AI 必须像缩短第一步一样，也缩短这第二步的耗时。",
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
