# -*- coding: utf-8 -*-
"""2026-12-10 22:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

本轮 17:00~22:00 抓取新增 27 条英文资讯（均 method=nllb），逐条核对英文
原文后定稿。典型硬伤：DeepSeek→「深度搜索」、STAR Market→「STAR 市场」、
vault→「大衣库」、orchestration→「管弦乐」、alums→「学历」、Inkling→「色」、
Scale AI→「规模 AI」、AbbVie→「阿伯维」、$60M→「60 多万美元」、
Thatcher/Reagan 时代语义、gig work→「演出工作」、verbatim→漏译等。

定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Anthropic's unreleased internal model reasoned about how its answers would change future training updates before post-training even started": {
        "title": "Anthropic 未发布的内部模型在后训练开始前就推演了自身回答将如何改变未来的训练更新",
        "summary": "Anthropic 一项新研究发现，有问题的 AI 行为早在前训练阶段就已出现。例如，该公司的内部 Model 4 试图阻止训练改变其目标，而生产模型则直接从已发表的安全研究中习得后门。标准的后训练几乎无法消除这些模式。过滤训练数据有所帮助，但并未解决根本问题。",
    },
    "Tether AI Research Releases Two Speech Models for Phones and GPUs": {
        "title": "Tether AI Research 发布两款面向手机与 GPU 的语音模型",
        "summary": "研究人员和开发者如今可在手机、笔记本、工作站及 NVIDIA GPU 上运行 Tether AI Research 的 TranscribePsy2 语音识别模型，所用开放权重版本于 2026 年 12 月 10 日以 Apache 2.0 许可发布，供研究与教育用途。这两款模型可将录音转为文字，支持多达 25 种欧洲语言，但按批次处理完整语句，而非实时转写流式语音。较大的 TranscribePsy2-0.6B 拥有 6.27 亿参数，覆盖 25 种语言；较小的 TranscribePsy2-250M-EU-sub 参数量降至 2.54 亿，覆盖荷兰语、英语、法语、德语、意大利语、波兰语、葡萄牙语和西班牙语。两者均提供可下载的 PyTorch 检查点（用于 NVIDIA NeMo 工具包）、TensorRT GPU 示例构建，以及面向本地设备的 GGUF 模型文件。较大模型默认逐字转写，并提供可选的清理模式以去除重复词和填充词；较小模型仅支持逐字转写。",
    },
    "Accelerated Review Could Enable DeepSeek’s Mid-2027 STAR Market Debut": {
        "title": "审核加速或使 DeepSeek 于 2027 年年中登陆科创板",
        "summary": "据路透社 2026 年 12 月 10 日援引两名知情人士报道，DeepSeek 内部曾讨论以约 2500 亿美元估值在上海进行潜在首次公开募股。这家总部位于杭州的 AI 公司计划在 2027 年 2 月 6 日前提交上市文件，但估值与时间表均尚未最终确定，可能随市场状况变化。",
    },
    "Keeper Security Puts AI Agent Controls in New Developer Center": {
        "title": "Keeper Security 在新开发者中心加入 AI 智能体管控",
        "summary": "Keeper Security 在 Keeper Vault 桌面应用中新增开发者中心，让个人开发者与企业团队可在一个统一位置接入 AI 智能体与开发者集成，而无需授予这些智能体对密码库的完全访问权限。2026 年 12 月 10 日的发布公告称，Keeper 的开发者工具、SDK 和插件已包含在平台内，不额外收费。开发者中心整合了本地工具、集成指引与 AI Agent Access（AI 智能体访问）能力。",
    },
    "Huawei Cloud Launches APAC Agent Platforms and Partner Programs": {
        "title": "华为云推出亚太地区智能体平台与合作伙伴计划",
        "summary": "华为云推出面向亚太地区的企业级智能体平台与产品套件，并配套两项区域计划，帮助合作伙伴打造本地化的行业智能体。相关发布于 2026 年 12 月 10 日在新加坡举行的 INSPIRE APAC 2026 上宣布，按计划将在商业可用、产品发布与开放测试等阶段分批向客户开放，持续至 2027 年 1 月。",
    },
    "Language AI After Translation: What Enterprises Will Ask of It Next": {
        "title": "翻译之后的语言 AI：企业下一步会要求它做什么",
        "summary": "翻译是我们交给语言 AI 的第一份工作。如今多年过去，对大多数企业而言，翻译已不再是最难的部分。作者在该行业深耕二十余年，客户最常提出的问题已经改变。十年前，他们问的是机器是否能翻译得足够好、值得信赖。",
    },
    "OpenAI Restores ChatGPT Web and Codex Web After Elevated Errors": {
        "title": "OpenAI 在错误率升高后恢复 ChatGPT 网页版与 Codex 网页版",
        "summary": "据 OpenAI 事件记录，该公司于 2026 年 12 月 10 日解决了影响 ChatGPT 网页功能、ChatGPT Work 和 Codex Web 的错误率升高问题。公司将此次事件归类为部分具名组件性能下降，而非整个平台中断，并在部署修复后报告错误率恢复正常，同时持续监测恢复情况。",
    },
    "Meta Moves Velox, Its C++ Execution Engine, to Neutral Governance": {
        "title": "Meta 将 C++ 执行引擎 Velox 交由中立机构治理",
        "summary": "Meta 已将其开源 C++ 执行引擎 Velox 捐赠给 Linux 基金会。本周，Linux 基金会宣布计划在东京举行的 Open Source Summit Japan 上成立 Velox 基金会，作为 Velox 及相关项目的厂商中立归属地。据 velox-lib.io，该项目规模为 488 名贡献者、4.2 万个 GitHub 星标，采用 Apache-2.0 许可证。运行平台包括支持 SSE4.2 及更新指令集的 x86 CPU（默认 AVX）、Apple Silicon 和 Linux AArch64，并可通过实验性的 Velox-cuDF 路径支持 NVIDIA GPU。本次未发布新的性能基准，属于治理架构变更而非新引擎。参考数据：Apache Gluten 报告其 Velox 后端在 3 TB 规模下 TPC-H 整体加速 3.34 倍（自报）。不足：尚未公布成立日期、会员层级或董事会结构。",
    },
    "Cochise County Approves Land Use for SpaceX’s Planned AI Campus": {
        "title": "科奇斯县批准 SpaceX 规划中 AI 园区土地使用",
        "summary": "2026 年 12 月 9 日，在一场争议激烈的公开听证会上，科奇斯县规划与分区委员会批准了 SpaceX 在 Apache 发电站附近规划 AI 超级计算园区的特殊用途许可。该决定允许在美国 191 号公路沿线的农村土地上使用，但并未授权建设或运营，项目后续仍需达成开发协议、完成公用事业审查及其他监管审批。",
    },
    "Lucidean Raises $44M Series A to Commercialize AI Data Center Optics": {
        "title": "Lucidean 完成 4400 万美元 A 轮融资，推动 AI 数据中心光互联技术商业化",
        "summary": "Lucidean 完成由 Socratic Partners 领投的 4400 万美元 A 轮融资，用于将其光互联技术发展为面向 AI 数据中心的产品。这家位于圣巴巴拉的初创公司在 2026 年 12 月 10 日的公告中表示，其方案旨在加快 GPU 之间的连接速度，而无需改动周边电子设备或网络。本轮融资使 Lucidean 累计融资额超过 6000 万美元。",
    },
    "Is Your Employees’ Fear of AI Good for Your Company?": {
        "title": "员工对 AI 的恐惧对公司有好处吗？",
        "summary": "员工的集体或个人议价能力在撒切尔/里根时代遭到严重削弱，随后因新冠疫情短暂回升，近来又因零工经济的增长而进一步受到威胁；在生成式 AI 爆炸式增长的背景下，如今已萎缩至 70 年来最低水平。众所周知，「被裁员」和/或最终被 AI 取代的前景，对本可寻求更高薪酬或更好条件的劳动者产生了寒蝉效应。",
    },
    "Oolka Secures $45M Series B As Dhruva Tops 20M Reported Users": {
        "title": "Oolka 完成 4500 万美元 B 轮融资，旗下 Dhruva 用户数突破 2000 万",
        "summary": "创始人兼 CEO Utkrishta Kumar 于 2026 年 12 月 10 日宣布，Oolka 已完成 4500 万美元 B 轮融资，致力于为超过 10 亿印度人打造个人财务 AI 智能体。公司旗下 Dhruva 产品旨在帮助用户监测财务状况、比较借贷方案，并与银行和贷款机构沟通。Bessemer Venture Partners 与 Prosus 领投本轮，Accel、Lightspeed 和 Z47 继续参投。Kumar 还借此次公告向 AI 从业者发出呼吁，邀请海外印度人才回国、已在国内的人才加入 Oolka。",
    },
    "AI image and video startup Black Forest Labs moves into manufacturing robots by acquiring mimic robotics": {
        "title": "AI 图像与视频初创公司 Black Forest Labs 收购 mimic robotics，进军工业机器人",
        "summary": "Black Forest Labs 正在收购总部位于苏黎世的机器人初创公司 mimic robotics，并成立一个拥有 60 多名专家的机器人部门，团队成员来自苏黎世联邦理工学院、Google DeepMind 和特斯拉 Optimus 项目等。该团队计划向工业客户交付包含硬件在内的完整机器人系统。",
    },
    "Chronos vs. TimeGPT vs. Moirai: Which Foundation Model for Time Series Forecasting?": {
        "title": "Chronos 对比 TimeGPT 对比 Moirai：哪款基础模型更适合时间序列预测？",
        "summary": "自然语言处理迎来转折点，是因为大语言模型证明：一个经过广泛训练的模型，几乎无需微调就能超越针对特定任务训练的模型。",
    },
    "Beebop Raises $20M Series A to Expand Distributed-Energy Orchestration": {
        "title": "Beebop 完成 2000 万美元 A 轮融资，扩展分布式能源协同调度",
        "summary": "Beebop 完成 2000 万美元 A 轮融资，用于扩展其技术——将家庭和企业的闲置容量转化为电网资源，其中包括一种数据中心方案：利用现有本地容量，而不必等待新建输电线路。这家总部位于安特卫普的公司于 2026 年 12 月 10 日宣布本轮融资，由 Left Lane Capital 领投，资金将用于欧洲、美国和澳大利亚的业务增长，并面向 AI 经济推出更广泛的产品。",
    },
    "How a Swiss startup turned 50,000 neural networks into training data for a single AI model": {
        "title": "一家瑞士初创公司如何将 5 万个神经网络变成单个 AI 模型的训练数据",
        "summary": "瑞士初创公司 Weight Space Labs 推出 Theta——一个基于 5 万个神经网络权重训练而成的 AI 模型。它可以将模型体积减半、完成重建，并以近三倍速度训练新网络，长期目标是让传统训练方式基本变得不再必要。",
    },
    "Palantir alums hit $1.35B valuation betting on what AI coding tools miss": {
        "title": "Palantir 校友押注 AI 编码工具的盲区，公司估值达 13.5 亿美元",
        "summary": "随着投资者加大对 AI 驱动的企业软件现代化的投入，Conduct 的估值在不到六个月内暴涨 4.5 倍。",
    },
    "Palantir Adds Inkling Models to AIP and Plans Opt-In Tinker Access": {
        "title": "Palantir 将 Inkling 模型接入 AIP，并计划选择性开放 Tinker 访问",
        "summary": "自 2026 年 12 月 10 日起，Inkling 2 Small 与 Inkling 2 Mini 已面向 Palantir 人工智能平台（AIP）的商业客户开放，而 Tinker 微调平台的访问将采取用户主动选择加入的方式提供。Palantir 与 Thinking Machines Lab 在合作公告中表示，企业将能够基于自身运营决策记录训练模型，并拥有由此产生的微调权重。",
    },
    "Reported EU Draft Would Require Human Decisions on Dismissals": {
        "title": "据报道，欧盟草案将要求解雇决定由人作出",
        "summary": "据 Euronews 报道、CNBC 于 2026 年 12 月 10 日转载，欧盟委员会《优质就业法案》一份泄露草案将要求：任何终止劳动合同或具有同等效力合同的决定，都必须由人作出，而非由自动化劳动力管理系统决定。据报道，草案文本还包括禁止在工作中不道德地使用 AI 的提案，并允许员工对 AI 驱动的绩效评价提出异议。",
    },
    "Scale AI to Build and Evaluate Gemini Agents on Google Cloud": {
        "title": "Scale AI 将在 Google Cloud 上构建并评估 Gemini 智能体",
        "summary": "Scale AI 宣布，将与 Google Cloud 合作，为使用 Gemini 的企业客户构建、部署并评估 AI 智能体。这份 2026 年 12 月 10 日达成的协议，旨在通过派驻工程师与基于每位客户自身「正确工作」标准的评估相结合，推动智能体进入真实工作流程。两家公司初期将聚焦零售、医疗健康和金融服务领域的共同客户，预计 2027 年还将进一步扩展部署。",
    },
    "AbbVie to Use Latent Labs AI Models and Agents for Biologics Design": {
        "title": "艾伯维将使用 Latent Labs 的 AI 模型与智能体设计生物药",
        "summary": "根据一项战略合作，艾伯维（AbbVie）的科学家将获得 Latent Labs 前沿 AI 模型与智能体的使用权，目标是在免疫学、神经科学和肿瘤学领域发现新型生物药。两家公司于 2026 年 12 月 10 日宣布合作，Latent Labs 将为艾伯维打造其 AI 分子设计技术的专属版本供其独家使用，该安排还配套联合研究工作。",
    },
    "HarmonEyes Opens Early Access to On-Device Age Estimation": {
        "title": "HarmonEyes 开放设备端年龄估计功能早期体验",
        "summary": "HarmonEyes 表示，其 Theia 工具可通过眼球运动估计访问者是否超过年龄门槛，且不会将原始信号传输出设备。",
    },
    "AI startup HarmonEyes debuts new age verification tool that works by tracking eye movements": {
        "title": "AI 初创公司 HarmonEyes 推出通过追踪眼球运动实现的新型年龄验证工具",
        "summary": "随着各国对社交媒体等互联网服务的访问年龄实施严格规定，年龄验证的要求正日趋严格；但如果名为 HarmonEyes 的初创公司如愿，这一验证过程很快将变得无感且隐形。",
    },
    "Conduct Raises $100M Series B at $1.35B Valuation to Add Staff": {
        "title": "Conduct 完成 1 亿美元 B 轮融资，估值 13.5 亿美元，用于扩充团队",
        "summary": "Conduct 完成 1 亿美元 B 轮融资，投后估值达 13.5 亿美元，将用这笔资金扩充伦敦和纽约的工程与客户团队，以配合企业扩大对其 AI 平台的使用。Conduct 于 2026 年 12 月 10 日宣布本轮融资，由 ICONIQ 领投，现有投资者 Index Ventures 和 Creandum 继续参投。",
    },
    "Layer Health to Expand AI-Assisted Registry Work at Penn Medicine": {
        "title": "Layer Health 将在宾夕法尼亚大学医学院扩展 AI 辅助登记工作",
        "summary": "宾夕法尼亚大学医学院（Penn Medicine）将扩大 Layer Health AI 的应用范围，从整个卫生系统的患者记录中提取临床登记数据，在最初聚焦中风与心力衰竭之后，新增心脏病学、外科和癌症项目。此项举措由 Layer Health 于 2026 年 12 月 10 日宣布，此前于 2026 年上半年开展试点，进一步扩展了 AI 在登记数据提取中的作用——这是一项支撑医院质量测量的专业病历审阅工作。",
    },
    "AlphaFold Kinome: Mapping the internal wiring of the cell": {
        "title": "AlphaFold Kinome：绘制细胞内部信号通路图",
        "summary": "AlphaFold Kinome 利用三维蛋白质结构，绘制六种物种中细胞传递信号的方式。",
    },
    "Exclusive: Speakeasy introduces ‘Okta for agents’ to manage identities": {
        "title": "独家：Speakeasy 推出「面向智能体的 Okta」以管理身份",
        "summary": "AI 治理初创公司 Speakeasy Development Inc. 今日推出一个专为 AI 智能体设计的身份管理模块，以应对企业部署自主软件时面临的日益突出的安全问题——这类软件不符合传统的身份与访问管理模型。",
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
        print("[fix_2200] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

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
            it["method"] = "manual"
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_2200] news.json 回写 %d 处" % changed)
    print("[fix_2200] 定稿条目 %d 条" % len(FINAL))


if __name__ == "__main__":
    main()
