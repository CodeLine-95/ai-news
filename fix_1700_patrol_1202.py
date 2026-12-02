# -*- coding: utf-8 -*-
"""2026-12-02 17:00 例行巡检：定稿本轮新增 NLLB 机翻缺陷。

17:00 自动抓取新增 22 条；NLLB 出现专名误译
（Classiq→「经典」、Apple Watch→「果钟」、Prior Labs→「之前的实验室」、
Eon→「欧恩」、Ian Buck→「爱恩·巴克」等）、金额倒置（$7B→「7 亿美元」）
与语义崩坏（Box 财报、制造业 human+machine→「交配」）。沿用既有策略：
人工定稿写入 data + JSON 覆盖表 + 代码层覆盖表 + 报告，防止下轮被模型覆盖。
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
    "NVIDIA’s Ian Buck: America’s SI Infrastructure Is Being Built at Home, and Headed to Orbit": (
        "NVIDIA 的 Ian Buck：美国超级智能基础设施正在本土建设，并走向轨道",
        "NVIDIA 的 Ian Buck 周二在华盛顿特区 GTC 大会上表示，公司明年将把 Vera Rubin 超级计算机送入轨道。"
        "Buck 发布了 NVIDIA Kyber Galaxy——与 SpaceX 联合重新设计、面向轨道计算的完整 Vera Rubin NVL72 系统，"
        "计划 2027 年发射。作为超大规模与高性能计算副总裁，他在里根大楼圆形剧场的一场直播聚光灯环节中发言，"
        "宣布富士康将率先在其得州休斯敦园区生产 NVIDIA DSX POD 集装箱，"
        "并介绍了面向智能体工具与数据的 NVIDIA Vera RTX PRO 服务器、面向实时智能体安全的 NVIDIA Groq 3 LPX、"
        "与 Cerebras 在分离式推理上的合作、NVIDIA 太空计算平台，以及用于聚变研究的 NVIDIA cuPlasma 库。",
    ),
    "NVIDIA’s Justin Boitano: Building the Technology Foundation for Safe, Secure Agents": (
        "NVIDIA 的 Justin Boitano：为安全可信的智能体构建技术根基",
        "NVIDIA 企业副总裁 Justin Boitano 周二在华盛顿特区 GTC 大会上表示，让智能体投入工作需要安全、可信的基础设施，"
        "NVIDIA 及其合作伙伴正为各行各业共同构建这类系统。「智能体是让 token 发挥作用的新一代应用，"
        "信任需要专为智能体设计的基础设施管控，」Boitano 说，「因此作为整个生态，我们需要重新设计整个技术栈，"
        "强化其安全性，为智能体时代做好准备。」他称今年早些时候 OpenClaw 的兴起，是他意识到个人智能体将真正承担有用工作的时刻。"
        "「如今，个人智能体无处不在。」",
    ),
    "House Advances Permitting Bill on AI Data Center Power Costs": (
        "众议院推进 AI 数据中心电力成本许可法案",
        "美国众议院于 2026 年 12 月 1 日以 213 票对 210 票通过一项程序性决议，"
        "为审议参议院全面的许可改革铺路，但法案本身并未获得通过。该决议涉及 H.R. 2347 的参议院修正案，"
        "其中包含《2026 年两党可负担性与就业法案》（BAAJA）。",
    ),
    "Classiq and Diraq Put Quantum Resource Estimates to the Silicon Test": (
        "Classiq 与 Diraq 将量子资源估算投入硅芯片实测",
        "该合作将利用 Diraq 的硅芯片设计，估算一个量子应用所需的物理量子比特数、运行时间与纠错开销。",
    ),
    "Eon raises $250M at $7B valuation to protect enterprise data and make it ready for AI": (
        "Eon 以 70 亿美元估值融资 2.5 亿美元，保护企业数据并为 AI 做好准备",
        "云数据平台初创公司 Eon.io Inc. 今日披露，已以 70 亿美元估值融资 2.5 亿美元，"
        "用于产品开发、拓展新市场及收购。Eon 成立于 2024 年，其软件旨在追踪企业拥有的数据、保护这些数据，"
        "并使其可用于人工智能应用。",
    ),
    "You can now use Claude by talking to your Apple Watch": (
        "现在可以通过 Apple Watch 语音使用 Claude",
        "全新的 Apple Watch 版 Claude 专用应用，让用户只需简单的语音指令即可与聊天机器人交互。",
    ),
    "Momentum in agentic AI powers Box to a comfortable earnings and revenue beat": (
        "智能体 AI 势头强劲，Box 盈利与营收双双超预期",
        "云内容公司 Box Inc. 今日公布第三季度财报，盈利与营收均超出市场预期，并给出乐观的未来指引。"
        "投资者对该财报反应积极，股价在盘后交易中继续走高，延续了常规交易时段的涨幅。",
    ),
    "The AI fragmentation tax: why disconnected infrastructure is costing enterprises": (
        "AI 碎片化税：为何彼此割裂的基础设施正在拖累企业",
        "随着企业苦于在五花八门的工具之间连接模型、硬件与智能体，「AI 碎片化税」正成为 AI 应用走向生产的障碍。"
        "从云原生向 AI 原生运营的转变，正在催生新的基础设施需求。",
    ),
    "Large CSV imports in Datasette (Datasette Advent Day 1)": (
        "Datasette 中的大规模 CSV 导入（Datasette 降临节日历第 1 天）",
        "我的开源项目 Datasette 今年积累了大量新功能，但我此前并未充分介绍它们。"
        "我决定今年 12 月用降临节日历的形式来弥补：圣诞节前每天发布一段短视频，演示 Datasette 或更广泛的插件生态的一项新功能。"
        "今天的视频介绍我几小时前刚在 Datasette 1.0a46 中加入的功能——大规模 CSV 导入。"
        "现在你可以通过浏览器上传工具把任意大小的 CSV 或 TSV 文件导入 Datasette 数据表："
        "文件在浏览器中流式解析，再分批发送到 Datasette 的插入 API。视频中我在几秒内导入了 2.6 万行 iNaturalist 观测数据。",
    ),
    "NVIDIA’s Rev Lebaredian: America’s Factory Comeback Pairs Humans With Machines": (
        "NVIDIA 的 Rev Lebaredian：美国制造业回归，人类与机器协同",
        "NVIDIA 物理 AI 仿真副总裁 Rev Lebaredian 周二在华盛顿特区 GTC 大会上表示，过去几轮技术浪潮都是数字化的，"
        "而下一轮将属于物理世界。他在会上发布了面向人形机器人与导航的新开放模型、一款通过安全认证的机器人芯片，"
        "以及与 Agile Robots 联合打造的研究型人形机器人。「我们必须真正在物理世界中制造实体来支撑它，」Lebaredian 说。"
        "他解释道，超级智能（SI）以能源为驱动力，规模化生产需要庞大的基础设施建设——这将创造就业并带动各行业增长。"
        "过去一年美国已在 SI 基础设施上投入超过 6000 亿美元，占 2025 年美国 GDP 增长的 25%，并支撑了 550 万个美国就业岗位。",
    ),
    "Amazon Releases Ergo: 1.1T Open-Weight MoE Model for Agentic Coding": (
        "Amazon 发布 Ergo：面向智能体编程的 1.1T 开放权重 MoE 模型",
        "Amazon 前沿模型研究部门（FMR）发布了 Amazon Ergo——面向软件工程与智能体工作流的开放权重模型。"
        "Ergo 是一个拥有 1.1 万亿参数的混合专家（MoE）Transformer，每个 token 激活 550 亿参数。"
        "该模型以可商用许可在 Hugging Face 上发布，首日即支持 vLLM 与 SGLang。"
        "对开发者而言，这是 Amazon 首个可下载、可微调、可自托管的前沿模型。"
        "规格速览：总参数 1.1 万亿、每 token 激活 550 亿，上下文 100 万 token、最大输出 12.8 万 token；"
        "运行需单节点至少 4 张 NVIDIA GB300（MXFP4）或 8 张 B200/B300/GB200；权重为 626 GB（MXFP4）/1.17 TB（MXFP8）/2.22 TB（BF16）。",
    ),
    "Prior Labs Releases TabPFN-4: A Tabular Foundation Model That Uses 10M Rows as Context in One Forward Pass": (
        "Prior Labs 发布 TabPFN-4：单次前向传播即可将 1000 万行数据作为上下文的表格基础模型",
        "Prior Labs 发布了其表格基础模型的新版本 TabPFN-4。该模型可在单次前向传播中将 1000 万行数据作为上下文，"
        "是 TabPFN-3.5 的 100 万行上限的 10 倍。对开发者而言，其卖点是大表格无需针对每个数据集训练，也无需调参循环。"
        "该模型已通过 Prior Labs API 上线。规格速览：上下文最多 1000 万行（扩展测试使用 500 列）；"
        "由 Prior Labs 托管运行，耗时在 1 张 NVIDIA RTX PRO 6000 上测得；目前尚无开放权重或量化版本。"
        "性能方面，在 Prior Labs 预览报告的 10 项基准中有 9 项排名第一（自报数据，单一随机种子）；"
        "最佳成绩是在 10 万行以上的 BeyondArena 表格上取得 1560 Elo，次优模型 RealMLP 为 1268；"
        "最差是 TabArena 的 1984 Elo，略低于 LimiX-2 的 1994。",
    ),
    "NVIDIA’s Kari Briski: Open Models Are Driving a ‘Fundamental Shift in Developing and Building Software’": (
        "NVIDIA 的 Kari Briski：开放模型正推动「软件开发与构建方式的根本转变」",
        "NVIDIA 开放模型与软件副总裁 Kari Briski 今日在华盛顿特区 GTC 大会的聚光灯环节开场时表示："
        "「我们正在经历一场软件开发与构建方式的根本转变。」她说，近 30 年来「开发者把逻辑和指令写进计算机」，"
        "「而现在我们有了能够推理、思考并朝目标行动的软件，这简直令人难以置信」。"
        "Briski 指出，这给每个组织都带来一个问题：「软件背后的那份智能归谁所有？」"
        "她说，Hugging Face 上下载量最高的 2000 个开放模型的发布者「遍布各地、来自四面八方——可以说是所有人」，"
        "涵盖研究人员、初创公司、模型优化者、企业以及运行本地智能体的个人。",
    ),
    "AWS debuts new Amazon Bedrock tools for reducing inference costs": (
        "AWS 推出新款 Amazon Bedrock 工具，降低推理成本",
        "Amazon Web Services Inc. 今日推出两款工具，帮助客户降低推理开支。"
        "这些技术在云巨头一年一度的 AWS re:Invent 大会上亮相。这家 Amazon.com 旗下公司还推出了新的云服务、"
        "一个开源大语言模型以及其最新芯片。",
    ),
    "Workspace Models Give Robots Lightweight Long-Term Memory": (
        "工作空间模型让机器人拥有轻量级长期记忆",
        "据 MIT News 于 2026 年 12 月 1 日报道，MIT 与卡内基梅隆大学的研究人员开发了「工作空间模型」（Workspace Models），"
        "将视觉语言推理从部署阶段前移到训练阶段，使机器人能够回忆先前的观察并快速反应。"
        "在仿真与真实世界的机械臂测试中，该系统拾取并收纳方块的成功率约为 92%，"
        "解决了内存密集型操作中的一项权衡难题。",
    ),
    "Google will allow you to opt out of AI training without losing your search history": (
        "Google 将允许用户退出 AI 训练，同时保留搜索历史记录",
        "据 TechCrunch 早前报道，Google 正在推出一项新设置，允许用户阻止其 AI 模型基于自己的活动数据进行训练，"
        "而无需关闭搜索历史记录。今年早些时候的政策要求用户关闭「搜索服务历史」选项才能阻止 Google 将其数据用于训练，新设置改变了这一做法。",
    ),
}


def put_override(path, key, value):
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
        body = re.sub(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", "", body, flags=re.M)
    additions = "".join("\n    %r: %r," % (en, zh) for en, zh in mapping.items())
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

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)

    with open(PY_FILE, "r", encoding="utf-8") as f:
        src = f.read()
    src = upsert_py_dict(src, "TITLE_OVERRIDES", {en: v[0] for en, v in FIXES.items()})
    src = upsert_py_dict(src, "SUMMARY_OVERRIDES", {en: v[1] for en, v in FIXES.items()})
    with open(PY_FILE, "w", encoding="utf-8") as f:
        f.write(src)

    import report
    report.main()

    print("[fix_1700_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
