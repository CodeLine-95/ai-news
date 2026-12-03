# -*- coding: utf-8 -*-
"""01:59 例行巡检：人工定稿本轮新增 15 条 NLLB 机翻硬伤并写入覆盖表。

NLLB 对专有名词存在系统性误译，本轮典型问题：
- Huang（黄仁勋）→「说…Hu」、LinkedIn→「链接」、Aside→「另外」
- DeepSeek→「深度搜索」、Method Security→「安全方法」、Akeyless→「无关键」
- MiniMax→「迷你马克斯」、Artificial Analysis→「人工分析」
人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0159patrol1204"

FIX = {
    "MiniMax Launches M4 for Efficient Serving on Chinese Accelerators": (
        "MiniMax 发布 M4，面向中国加速器的高效推理",
        "MiniMax 于 2026 年 12 月 3 日推出 MiniMax M4——一个 2.74 万亿参数模型，专为在包括国产硬件在内的各类加速器上高效训练与推理而设计。这一原生多模态混合专家（MoE）模型每个 token 激活 660 亿参数，并支持 100 万 token 的上下文窗口。",
    ),
    "Kardome Introduces Loom to Build On-Device Voice AI for Manufacturers": (
        "Kardome 推出 Loom，助力厂商打造端侧语音 AI",
        "Kardome 的 Loom 可根据厂商的芯片组与麦克风布局预置一套语音技术栈。公司预计 2027 年初上市。",
    ),
    "Aside Raises $6 Million to Build an AI Agent Into the Browser": (
        "Aside 融资 600 万美元，将 AI 智能体嵌入浏览器",
        "Aside 完成 600 万美元种子轮融资，并同步推出新版 AI 浏览器。其智能体可在用户已打开的会话中工作，对敏感操作会弹出批准提示。",
    ),
    "Artificial Analysis Launches Tokedex for Benchmark-Based AI Routing": (
        "Artificial Analysis 推出 Tokedex，实现基于基准的 AI 路由",
        "Artificial Analysis 于 2026 年 12 月 3 日发布 Tokedex——一款面向跨 AI 模型提供商的应用与编码智能体的开源路由器及 token 管理网关。这款 MIT 许可软件将基于基准的模型选择与请求追踪、支出控制、重试和备用模型相结合。Tokedex 把公司的智能、速度与成本基准应用于实时请求路由。",
    ),
    "Sagi Rodin, CEO and Co-Founder of Agen.co – Interview Series": (
        "Agen.co 首席执行官兼联合创始人 Sagi Rodin 访谈录",
        "Sagi Rodin 是 Agen.co 的首席执行官兼联合创始人，也是身份基础设施公司 Frontegg 的联合创始人——该公司由他于 2019 年与 Aviad Mizrachi 共同创立。在创立 Frontegg 之前，Rodin 曾在 Check Point 软件技术公司担任技术领导职务，包括云安全总监。他目前的工作聚焦于将身份与访问控制扩展至 AI 智能体，重点涉及任务级权限、运行时授权与人类问责。",
    ),
    "Huang Says Nvidia Halted Megaspeed Chip Shipments Over Inspections": (
        "黄仁勋称 Nvidia 因检查问题停止向 Megaspeed 出货芯片",
        "据 TechCrunch 2026 年 12 月 3 日报道，Nvidia 首席执行官黄仁勋向参议员表示，因担心芯片走私至中国，在对方抵制设备检查后，公司于 2025 年 6 月停止向马来西亚数据中心运营商 Megaspeed 出货 AI 芯片。黄仁勋称，总法律顾问 Tim Teter 将 Megaspeed 列入禁运名单。",
    ),
    "Vertafore Launches Velocity Configuration Agent for MGA Workflows": (
        "Vertafore 推出 Velocity 配置智能体，服务 MGA 工作流",
        "Vertafore 于 2026 年 12 月 3 日宣布，其 Velocity 配置智能体已在 Surefyre 中上线，为管理型总代理（MGA）的管理员提供自然语言方式生成保险计划配置，内部测试显示相关任务可节省 65% 的时间。该产品面向管理员与配置专家之间的交接环节。",
    ),
    "Salesforce gives AI agents identities of their own and a collective memory": (
        "Salesforce 为 AI 智能体赋予独立身份与集体记忆",
        "Salesforce 今日宣布对其智能体 AI 基础设施推出两项核心更新：智能体身份（Agent Identity）与智能体记忆（Agent Memory），为 AI 智能体增加身份与记忆能力，增强企业对智能体行为及学习方式的控制。企业 AI 行业正从「构建智能体」转向「运营智能体集群」。",
    ),
    "Method Security Raises $140M Series B at $1.4B Valuation to Grow AI Defense": (
        "Method Security 完成 1.4 亿美元 B 轮融资，估值 14 亿美元，扩张 AI 防御业务",
        "Method Security 于 2026 年 12 月 3 日宣布完成 1.4 亿美元 B 轮融资，估值 14 亿美元，由 Elad Gil 与 Thrive Capital 领投，用于扩充其 AI 网络安全任务平台背后的工程与部署团队。所得资金还将用于进一步开发平台。",
    ),
    "Akeyless Maps What AI Agent Credentials Can Access": (
        "Akeyless 梳理 AI 智能体凭证可访问的范围",
        "Akeyless 将凭证与其可访问的系统关联起来，为安全团队提供更多上下文，以判断应优先修复哪些权限。",
    ),
    "LinkedIn still has a ton of AI posts": (
        "LinkedIn 上仍充斥大量 AI 生成的帖子",
        "据彭博社报道，AI 内容检测公司 GPTZero 称，其检测到的完全由 AI 撰写的 LinkedIn 帖子比例从 3 月的约 30% 升至 7 月的 42%。尽管 LinkedIn 在 5 月宣布政策，限制平台上 AI 灌水帖子、评论和回复的可见度——其定义为「低质量、AI 生成的内容，表面看似精美，却缺乏任何独特视角或实质」——这一趋势仍在上升。",
    ),
    "Marc Theermann, Co-Founder and CEO of Dynamic Creatures – Interview Series": (
        "Dynamic Creatures 联合创始人兼首席执行官 Marc Theermann 访谈录",
        "Marc Theermann 是 Dynamic Creatures 的联合创始人兼首席执行官，正在为酒店与娱乐行业打造交互式角色机器人。此前他担任波士顿动力公司（Boston Dynamics）首席战略官，参与组建公司商业组织并将先进机器人系统投入客户部署。他的职业经历还包括在 Google、Millennial Media 和 AdMeld 担任高级领导职务。",
    ),
    "DeepSeek Requires Safety Margin for Frontier Open-Weight Releases": (
        "DeepSeek 要求前沿开放权重发布须留有安全余量",
        "根据 DeepSeek 于 2026 年 12 月 3 日披露的 2026 年 12 月系统性风险政策，当模型在所覆盖的风险领域达到前沿水平、却缺乏充分记录的安全余量时，公司可能暂缓开放权重发布。政策对开放许可下公开下载参数（目前为 MIT 许可）与托管在 DeepSeek 网页及 API 服务上的模型分别设定了测试标准。",
    ),
    "‘The board did not ask me to leave,’ Jensen Huang says": (
        "黄仁勋：「董事会并没有要求我离开」",
        "Nvidia 首席执行官黄仁勋作证称，他因与一名高级员工发生关系、违反公司行为准则而从 Nvidia 辞职。",
    ),
    "Bank Customers Want AI Disclosure and a Way to Reach a Person": (
        "银行客户希望 AI 使用透明，并能联系到真人",
        "Alchemer 发现，使用 AI 的客户愿意将部分银行业务委托给 AI，但大多数受访者希望银行在使用 AI 时予以披露。",
    ),
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    for p in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(p, p + ".bak." + STAMP)

    data = load(DATA)
    hits = 0
    for it in data.get("items", []):
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1
    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
