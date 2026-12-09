# -*- coding: utf-8 -*-
"""2026-12-10 03:00 例行巡检：定稿本轮新增 11 条的 NLLB 机翻硬伤。

主要问题：标题截断（「调整调节」「根据默认情况下启用了」）、专名误译
（Perplexity→迷性、World Mechanics→世界机械公司、Hugging Face→拥抱面孔、
LangChain/LangSmith→长链/长史密斯、Hercules→赫拉克勒斯、General Catalyst→通用催化剂、
Anthropic→人类技术、Zenarate→泽纳莱特）、语义崩坏（crypto vs. Cloudflare、
compute-driven jump、container repos 等）。逐条定稿后写覆盖表（JSON + 代码层
manual_overrides）并回写 news.json。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
MO_FILE = os.path.join(BASE, "manual_overrides.py")

FINAL = {
    "Evolve Orchestrate Brings Controls to Regulated Service Workflows": {
        "title": "Evolve Orchestrate 为受监管行业的服务工作流带来管控能力",
        "summary": "Zenarate 于 2026 年 12 月 9 日正式推出 Evolve Orchestrate，为企业提供一个平台，可从初始触发到结案全程协调客服案例，串联 AI 智能体、人工团队与企业系统。它支持跨行业的复杂服务工作流，重点面向银行、信用合作社与保险公司。由业务定义的规则管控必需步骤、时限与审批，确保关键操作不依赖 AI 自行裁量。",
    },
    "OpenAI says its internal model's compute-driven jump unlocks \"exciting frontier capabilities\"": {
        "title": "OpenAI 称其内部模型由算力驱动的跃升解锁了「令人兴奋的前沿能力」",
        "summary": "OpenAI 训练了一个内部 AI 模型，在流体力学、结构力学与机器人仿真中自主优化工程设计。有了更多推理时间，其在从未见过的任务上的平均得分从 0.26 翻倍至 0.52。OpenAI 认为这一方法有望「为下一代模型解锁令人兴奋的前沿能力」。",
    },
    "Perplexity Adds Multiplayer Collaboration to AI Teammates": {
        "title": "Perplexity 为 AI 队友新增多人协作功能",
        "summary": "Perplexity 于 2026 年 12 月 9 日推出多人协作版 Teammates，让同事与多个 AI 智能体可在同一个项目中使用相同文件、编辑同一批交付物。这一变化把 Teammates 从单人任务扩展到可汇聚整个团队贡献的共享工作。该功能已在网页端向 Perplexity Max 订阅用户开放，也向企业管理员在后台启用 Teammates 的组织开放。",
    },
    "Meta Brings Muse Personal AI Agent to Messenger and Facebook": {
        "title": "Meta 将 Muse 个人 AI 智能体带入 Messenger 和 Facebook",
        "summary": "Meta 的 Muse 个人 AI 智能体现已在 Messenger 和 Facebook 上线，让用户能在日常聊天的应用里查找周末计划、设置提醒、完成待办任务。这份 2026 年 12 月 9 日的公告由 Muse 的认证账号联合 Messenger 与 Facebook 官方账号发布。此次扩展把一个能够实际执行操作、而不只是回答问题的智能体，接入了 Meta 旗下另外两款通信服务。",
    },
    "World Mechanics Raises $30M Pre-Seed for Physical AI Interpretability": {
        "title": "World Mechanics 完成 3000 万美元种子前轮融资，攻克物理 AI 可解释性",
        "summary": "World Mechanics 完成由 Andreessen Horowitz 领投的 3000 万美元种子前轮融资，用于推进物理 AI 的可解释性研究——即审视模型在内部学到了什么、这些知识如何改进模型。公司在 2026 年 12 月 9 日的公告中表示，目标是让这类检视成为物理 AI 系统开发、测试与部署中的常规工程步骤。",
    },
    "Matthew Prince’s security warning has turned X into crypto vs. Cloudflare": {
        "title": "Matthew Prince 的安全警告让 X 上掀起加密货币与 Cloudflare 之争",
        "summary": "Cloudflare 首席执行官 Matthew Prince 在 X 上点燃了一场风波：他隐晦提及比特币的安全缺陷后，加密货币社群转而攻击他。周二，Prince 转发了 X 用户 Sami Ferahi 的帖子。Ferahi 猛烈抨击比特币持有者，指责他们天真、没有认真对待量子计算的威胁。Prince 跟进补充道：「而且结果显示，这甚至不需要量子计算机……」一些人将其解读为暗指 OpenAI 与 Anthropic 最近宣布的发现——支撑互联网大部分加密体系的密码学存在「弱点」。",
    },
    "Anthropic Starts Enabling Claude’s Microsoft 365 Write Tools by Default": {
        "title": "Anthropic 开始默认启用 Claude 的 Microsoft 365 写入工具",
        "summary": "Anthropic 正逐步为符合条件的 Claude Team 与 Enterprise 组织启用此前默认关闭的 Microsoft 365 写入工具，将其切换为「每次询问」，除非管理员已将其屏蔽。此次推送于 2026 年 12 月 9 日开始，面向在 2026 年 11 月 9 日之前首次添加该连接器的组织：Claude 现在可在征询批准后发送邮件、管理日历事件和发布 Teams 消息，而不再是一律禁用这些能力。",
    },
    "LangChain Launches LangSmith Managed Agents for Persistent AI Agents": {
        "title": "LangChain 推出 LangSmith Managed Agents，打造可持续运行的 AI 智能体",
        "summary": "团队现在可使用 LangChain 的 LangSmith Managed Agents，构建能在后台持续推进目标、保留此前工作信息、并通过 Slack 和 Gmail 等渠道与多名用户互动的 AI 智能体。LangChain 于 2026 年 12 月 9 日推出该服务，把在 LangSmith Studio 中的自然语言原型设计与通往完整 Python 或 TypeScript 开发的路径结合起来。文档将 Managed Agents 在 LangSmith Cloud 与自带云（BYOC）上标注为测试版。",
    },
    "World Mechanics debuts with $30M to open the black box of physical AI": {
        "title": "World Mechanics 正式亮相，获 3000 万美元揭开物理 AI 的黑箱",
        "summary": "World Mechanics 正式亮相，完成 3000 万美元融资，致力于打开物理 AI 的黑箱。",
    },
    "Google brings rival AI models into its Gemini business agent while launching \"Minis\" as AI teammates": {
        "title": "Google 将竞争对手的 AI 模型引入 Gemini 商业智能体，同时推出「Minis」作为 AI 队友",
        "summary": "Google 正面向全球企业推出其 Gemini 智能体，允许它在自有模型之外，同时使用 Anthropic 的 Claude 和 OpenAI 的模型。新推出的「Minis」定位为 AI 队友，拥有各自的公司邮箱地址。",
    },
    "AI App Builder Hercules Raises $41M Series A Led by General Catalyst": {
        "title": "AI 应用构建平台 Hercules 完成 4100 万美元 A 轮融资，General Catalyst 领投",
        "summary": "据 TechCrunch 2026 年 12 月 9 日报道，AI 应用构建平台 Hercules 完成由 General Catalyst 领投的 4100 万美元 A 轮融资，致力于将 AI 生成的软件置于企业日常运营的核心。Andreessen Horowitz 参与本轮，并曾在 2025 年进行过一笔未披露金额的 500 万美元种子投资，使 Hercules 已披露的融资总额达到 4600 万美元。",
    },
    "Hugging Face Introduces Container Repos to Host OCI Images Alongside Models": {
        "title": "Hugging Face 推出 Container Repos，可与模型一同托管 OCI 镜像",
        "summary": "Hugging Face 新增 Container Repos——一个位于 cr.hf.co 的 OCI 镜像仓库，与 Hub 上的模型并列，并使用 Xet 在分块级别对镜像层进行去重。",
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
        print("[fix_0300_1210] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    # 代码层覆盖表 manual_overrides.py（追加，避免线上持久卷不更新）
    with open(MO_FILE, "r", encoding="utf-8") as f:
        mo = f.read()
    t_sec = mo.split("TITLE_OVERRIDES", 1)[-1].split("SUMMARY_OVERRIDES", 1)[0]
    s_sec = mo.split("SUMMARY_OVERRIDES", 1)[-1]
    add_t = []
    add_s = []
    for en, vals in FINAL.items():
        if ("'%s':" % en) not in t_sec and ('"%s":' % en) not in t_sec:
            add_t.append("    %r: %r," % (en, vals["title"]))
        if ("'%s':" % en) not in s_sec and ('"%s":' % en) not in s_sec:
            add_s.append("    %r: %r," % (en, vals["summary"]))
    if add_t:
        mo = mo.replace("\n}\n\nSUMMARY_OVERRIDES", "\n" + "\n".join(add_t) + "\n}\n\nSUMMARY_OVERRIDES", 1)
    if add_s:
        idx = mo.rfind("\n}")
        if idx != -1:
            mo = mo[:idx] + "\n" + "\n".join(add_s) + mo[idx:]
    with open(MO_FILE, "w", encoding="utf-8") as f:
        f.write(mo)
    print("[fix_0300_1210] manual_overrides.py 追加 title %d / summary %d" % (len(add_t), len(add_s)))

    # 回写 news.json
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    items = data["items"] if isinstance(data, dict) and "items" in data else data
    for it in items:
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
    print("[fix_0300_1210] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
