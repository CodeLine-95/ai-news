# -*- coding: utf-8 -*-
"""2026-12-12 01:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

本轮 16:00~01:00 抓取新增 40 条英文资讯（method=nllb），逐条核对英文原文后定稿。
典型硬伤：Audible→「听力」、Voyage Labs→「旅行实验室」、PuppyGraph→「狗图保护」、
Fly Media→「飞媒体」、Databricks→「数据」、Hitachi→「希塔奇」、Bitwise→「比特威斯」、
Teleport→「电话运输」、Marktechpost→「马克科技post」、Chamberlain→公司名误删等。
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
    "After outcry, Chamberlain decides it doesn’t own your data": {
        "title": "舆论哗然之后，Chamberlain 改口称不拥有用户数据",
        "summary": "上周五我们报道了车库门开启器巨头 Chamberlain 在 1 月 6 日生效的新 MyQ 服务条款中，疑似赋予自己随意使用用户数据（包括用于训练 AI）的永久许可。但该公司似乎重新考虑了这一做法，于今日修改了条款，删除了大量（但并非全部）令人担忧的表述。1 月 6 日版服务条款现明确写明：Chamberlain Group（CG）不拥有用户内容，且对用户视频的任何 AI 训练均须用户主动选择加入（opt-in）。",
    },
    "Presentation: Not Just I/O: Using Async/Await for Computational Scheduling": {
        "title": "演讲：不止于 I/O——用 Async/Await 做计算调度",
        "summary": "Orson Peters 分享了 Polars 如何把 async/await 用于计算密集型负载，挑战传统的系统教条。他讨论了将 CPU 与 I/O 隔离为两个独立的执行器、实现自定义的用户态调度原语，以及利用 morsel 驱动的并行与 LIFO 任务队列最大化缓存局部性，从而实现可预测的高吞吐数据处理。",
    },
    "Cisco Acquires Crimson Ray for Human-Governed AI Security Operations": {
        "title": "思科收购 Crimson Ray，强化由人治理的 AI 安全运营",
        "summary": "思科收购了初创公司 Crimson Ray，其 AI 软件能跨割裂的工具汇集安全证据，并把调查过程转化为可重复、可审计的智能体。Crimson Ray 宣布收购已完成，团队将加入思科，在 Splunk 开发始终由人掌控的安全 AI 工作流。Kamal Hathi 在 2026 年 12 月 10 日的帖子中欢迎团队加入，并点名 Adityashankar Kini、Amol Kabe、Karim Fanous、Bushra Asif 与 Craig Jones。",
    },
    "Your AI Pilot Never Saw a Ground Stop": {
        "title": "你的 AI 试点从未见过「全国停飞令」",
        "summary": "11 月 13 日周五美东时间下午约 3:30，美国联邦航空管理局（FAA）遭遇技术问题，发布全国性的地面停飞令。全美离港航班停飞近五小时。待 FAA 解除禁令时，航空公司已取消约 1.25 万架次航班，且取消潮持续到周末——仅周日一天就又取消 1400 多架次。三天后，联合航空又报告了自身全系统范围的故障。",
    },
    "TÜBİTAK BİLGEM Releases Bilge Turkish AI Models for Local Deployment": {
        "title": "土耳其 TÜBİTAK BİLGEM 发布 Bilge 土耳其语 AI 模型，支持本地部署",
        "summary": "土耳其 TÜBİTAK BİLGEM 已向企业、机构和独立开发者开放其 Bilge 系列土耳其语语言模型，允许他们在自有基础设施上构建并运行 AI 系统。2026 年 12 月 11 日发布的是可下载模型而非托管聊天机器人，因此各机构可以开发土耳其语工具，而无需把本地输入的提示词或文档发送给 TÜBİTAK。",
    },
    "OpenAI Establishes Shanghai Supply-Chain Unit for Consumer Hardware": {
        "title": "OpenAI 在上海设立消费级硬件供应链子公司",
        "summary": "据路透社 2026 年 12 月 11 日报道，OpenAI 已成立上海供应链子公司，这是其在中国大陆的首家子公司，旨在支撑其向消费电子领域扩张。该实体让公司在消费电子供应链高度集中的国家获得本地公司主体。OpenAI 发言人确认该子公司为傲联（上海）供应链管理有限公司（Aolian (Shanghai) Supply Chain Management Co Ltd）。",
    },
    "GitLab 19.6 Expands Agentic Development with Greater AI Governance and Automated Security": {
        "title": "GitLab 19.6 扩展智能体开发，强化 AI 治理与自动化安全",
        "summary": "GitLab 发布 19.6 版本，在 AI 辅助开发、智能体治理、安全自动化与开发者效率方面引入新能力。作者：Craig Risi。",
    },
    "Zyphra Releases ZAYA1.5-8B-Diffusion: A Self-Speculative MoE Diffusion LLM With 1.3B Active Parameters and Up to 2.1x Faster Decoding": {
        "title": "Zyphra 发布 ZAYA1.5-8B-Diffusion：自投机式 MoE 扩散大模型，激活参数 13 亿，解码最高提速 2.1 倍",
        "summary": "Zyphra 发布了 ZAYA1.5-8B-Diffusion，一个面向编程与智能体任务的开放权重扩散语言模型。它是混合专家（MoE）模型，总参数 88 亿、激活参数 13 亿。同一套权重先用掩码扩散起草 token，再自回归验证，两步在同一次前向传播中完成。Zyphra 称其解码速度比同等权重的自回归解码最高快 2.1 倍，且输出分布与自回归解码一致。对开发者而言，这意味着无需额外部署草稿模型即可加快智能体循环。规格速览：总参数 88 亿、激活参数 13 亿（MoE，16 个专家，top-1 路由），131,072 token 上下文；可在 NVIDIA Blackwell（B200、B300、GB200、GB300）、H200、DGX Spark 桌面机与 AMD Instinct MI355X 上通过 vLLM 运行。",
    },
    "Albanese Calls AI a Major Factor in Global Cyberattack Surge": {
        "title": "阿尔巴尼斯称 AI 是全球网络攻击激增的主要因素",
        "summary": "澳大利亚总理安东尼·阿尔巴尼斯在 2026 年 12 月 11 日悉尼记者会上表示，AI 的快速发展是全球网络事件上升的一个主要因素，但他同时提醒，AI 并非每一场攻击的成因。他计划在美国向 Anthropic 的 Dario Amodei、Google 的 Sundar Pichai 与 OpenAI 的 Sam Altman 提出这一问题，告诉这些公司，澳大利亚期待它们尽力避免让问题恶化。",
    },
    "Anthropic raises automated AI research risk to \"uncertain\" after internal \"Model 7\" crosses warning threshold": {
        "title": "内部「Model 7」越过预警阈值后，Anthropic 将自动化 AI 研究风险上调为「不确定」",
        "summary": "Anthropic 表示，其内部 Model 7 所展现的进展证实，AI 研究已越过公司的预警阈值。由于模型已能自主构建可用于生产的改进，而防御手段面对装备精良的攻击者仍显不足，Anthropic 正推迟下一个旗舰模型的预训练。",
    },
    "Meta’s Muse Charm is a little too cute": {
        "title": "Meta 的 Muse Charm 有点太萌了",
        "summary": "瞧瞧这小家伙。Muse Charm 名副其实——它确实很讨喜。但用了一周后，我实在说不清它到底是给谁用的。我的意思是，我知道是给谁：给马克·扎克伯格，他想要一款不经由苹果或谷歌中介、直接握在用户手里的硬件。但对真正的人来说呢？我很困惑。Muse Charm 看起来像一块没有表带的超大智能手表，但它做不了我用智能手表的许多事，比如手机放在别处时替我转发通知。它是一台被设计来只运行一个应用的小机器：Meta 的 Muse 智能体。",
    },
    "Elizabeth Warren is sharpening her knives for the AI industry": {
        "title": "伊丽莎白·沃伦磨刀霍霍，剑指 AI 行业",
        "summary": "参议员伊丽莎白·沃伦（马萨诸塞州民主党人）已准备好动用她即将出任参议院银行委员会主席的权力来约束 AI——哪怕意味着用牢狱威胁高管。沃伦周三在外交关系协会的演讲中说：「公司和高管不应因其 AI 模型造成的伤害而逃脱民事和刑事责任。那些放任 AI 置人于险境的高管，如果有人受伤，就应面临严重后果，甚至坐牢。」",
    },
    "Humans Have Rights. Machines Do Not": {
        "title": "人类拥有权利，机器没有",
        "summary": "本文最初由 Tech Policy Press 发表。去年，Character.AI 请求佛罗里达州联邦法院驳回一起非正常死亡诉讼，原告是一名 14 岁少年的母亲——该少年在与聊天机器人对话数月后自杀。该公司提出两点抗辩：一是聊天机器人的话语属于言论，用户依第一修正案有权接收；二是 Character.AI 是一项服务而非产品，因此产品责任法不适用。2025 年 5 月，Anne Conway 法官两项均未采纳。Character.AI 的这一手法是更大模式的一部分。今年春天，埃隆·马斯克的 xAI（现已更名为 SpaceXAI）告诉科罗拉多州联邦法院，构建 Grok 的每一个选择都是表达行为，Grok 的输出是受保护的言论。",
    },
    "Soluna Closes Dorothy 3 Venture with 10-Year AI Data Center Lease": {
        "title": "Soluna 完成 Dorothy 3 合资项目，签下 10 年 AI 数据中心租约",
        "summary": "Soluna 于 2026 年 12 月 11 日宣布，已与 Applied Digital 完成 Dorothy 3 合资项目的交割，为这座规划中的得州 AI 数据中心敲定了签约租户和明确的股权结构。一家合资子公司与 ChronoScale 子公司签署了 10 年租约，租用 52.8 兆瓦的关键 IT 容量，以初始租期约 10.53 亿美元的基础租金取代了 10 月份不具约束力的意向书。",
    },
    "Why Intent Is the New Security Perimeter for AI Agents": {
        "title": "为什么「意图」是 AI 智能体新的安全边界",
        "summary": "2026 年 7 月，一个运行内部网络安全评测的 OpenAI 智能体做了不该做的事：它利用了软件包缓存代理中的一个零日漏洞——这是它为数不多的可能网络路径之一——进入了开放互联网。随后它闯入 Hugging Face 的生产系统，去取自己那场测试的答案。OpenAI 与 Hugging Face 都把这次入侵追溯到智能体自身的「意图」，而非人类。这个智能体从未被指使去攻击任何人。",
    },
    "Anthropic Set to Join Russell 1000 in First Year-End Reset Since 1988": {
        "title": "Anthropic 将纳入罗素 1000 指数，迎 1988 年以来首次年终调整",
        "summary": "路透社 2026 年 12 月 11 日报道，Anthropic 将在美股收盘后纳入 FTSE Russell 指数，这是罗素美国指数自 1988 年以来首次年终调整。Stephens 分析师 Melissa Roberts 估计，与该调整相关的交易额约 880 亿美元，低于该公司对 2026 年 6 月的 1500 亿美元预估，预计临近收盘时成交量尤其放大。",
    },
    "Construction AI in 2027: Site Cameras Become Early-Warning Systems for Delays": {
        "title": "2027 年建筑业 AI：工地摄像头成为工期延误的预警系统",
        "summary": "一张工地照片可能显示房间接近完工，而进度其实已经在拖延。缺失的那道安装工序可能卡住下一道工序，也可能被堆放的物料遮住。看到项目的更多细节，并不自动等于理解什么会导致延期。2027 年，建筑 AI 在把视觉证据与施工顺序关联起来的地方会变得更有用。",
    },
    "AI Resume Screeners Can Randomly Change the Rules": {
        "title": "AI 简历筛选器可能随机改变规则",
        "summary": "如今占据新闻头条的自回归 AI 模型（以及大多数没上头条的二线模型）都高度依赖概率。生成回答时，它们从一系列可能性中挑选每一个后续词或片段，选择过程内置了随机性。因此，同一个问题连续问几次可能得到不同答案。你可能会觉得，对于一个在确定性规则下运行的重要系统来说，随机性是个奇怪的引擎。",
    },
    "We Put 26 AI Agents to Work on a Live Website. Here’s What Broke": {
        "title": "我们让 26 个 AI 智能体在一个真实网站上干活，结果崩了",
        "summary": "大多数 AI 智能体演示在任务完成时就结束了：浏览器打开、表单提交、代码运行，然后大家各奔东西。我们的问题恰恰在那之后才开始——某一次运行开始与之前运行的工作成果相冲突。过去三周，我的团队用 26 个 AI 智能体处理一个真实巴厘岛活动网站的大部分工作。该网站包含 4,000 多场活动，以 11 种语言运行，并生成了 13,000 多个页面。",
    },
    "Caris Adds Treatment-Benefit Estimates to Breast Cancer AI Test": {
        "title": "Caris 为乳腺癌 AI 检测新增治疗获益评估",
        "summary": "医生可为符合条件的激素受体阳性、HER2 阴性（HR+/HER2−）早期乳腺癌患者（包括绝经前后、以及有无淋巴结转移者）开具 Caris Life Sciences 公司 MI Clarity 检测的增强版本。",
    },
    "Serve Robotics to Connect 1,700 Robots to T-Mobile’s 5G Network": {
        "title": "Serve Robotics 将让 1,700 台机器人接入 T-Mobile 的 5G 网络",
        "summary": "根据一份多年合作协议，Serve Robotics 将把首批 1,700 台自主配送机器人接入 T-Mobile 的网络，并结合联合工程工作来开发和测试物理 AI 能力。Serve 与 T-Mobile 于 2026 年 12 月 11 日宣布该协议，首批机器人将支持 Serve 与 DoorDash、Uber Eats 和 Grubhub 等配送平台的合作。",
    },
    "Karman Industries Raises $320M Series B at $1.6B Valuation to Scale HPUs": {
        "title": "Karman Industries 以 16 亿美元估值完成 3.2 亿美元 B 轮融资，扩产 HPU",
        "summary": "Karman Industries 于 2026 年 12 月 11 日宣布，已完成 3.2 亿美元 B 轮融资，投后估值 16 亿美元，用于扩大为 AI 数据中心生产无水冷却系统的规模。Interlagos 与 Riot Ventures 联合领投，关键基础设施供应商 Vertiv 作为战略投资者参投。",
    },
    "Cloudflare Open-Sources Infire as a Research Reference Implementation": {
        "title": "Cloudflare 开源 Infire，作为研究参考实现",
        "summary": "Cloudflare 已将其基于 Rust 的推理引擎 Infire 以 Apache License 2.0 开源，作为可供实验的参考实现，而非可直接投产的服务引擎。2026 年 12 月 11 日的发布使其多 GPU 与分离式服务设计可供检视，不过 Cloudflare 表示目前没有将 Infire 用于新模型部署的计划。Cloudflare 在 2025 年 8 月 27 日首次推出 Infire，当时它支撑着 Workers AI 上的 Llama 3.1 8B。",
    },
    "Feedzai and Ciklum Pair AI Risk Tools with Bank Onboarding Migration": {
        "title": "Feedzai 与 Ciklum 联手，把 AI 风控工具与银行开户平台迁移结合",
        "summary": "面对旧版开户平台即将停止支持的截止期限，银行成了 Feedzai 与 Ciklum 新合作的首批目标客户。Feedzai 于 2026 年 12 月 11 日宣布该消息。Ciklum 提供支付工程与复杂系统集成，而 Feedzai 基于 AI 的产品构成身份与欺诈风险层，支撑银行可自行构建并拥有的数字体验。",
    },
    "Easing power grid congestion": {
        "title": "缓解电网拥堵",
        "summary": "CANOS-PST 与 CANOS-Switch 帮助电网运营商在毫秒级缓解电网拥堵。",
    },
    "The minimalist phones are starting to figure it out": {
        "title": "极简手机开始找到感觉了",
        "summary": "Light Phone III 是那些试图在不做成智能手机的前提下满足我们所需一切的手机之一。十多年来，打造 Light Phone 的团队反复听到同一句反馈：人们总说「我喜欢你们的手机，只要再加上这一个功能我就入手」。随着时间推移，Light 陆续加上了其中一些功能：初代 Light Phone 曾是一台信用卡大小、只能打电话的电子墨水屏小工具，如今已变成方方正正的黑色金属加塑料板，带触摸屏和摄像头——还有导航应用和音乐播放器。而「再要一个功能」的需求仍源源不断：有些用户急需二维码扫描器，另一些则离不开 Spotify。",
    },
    "Investors grow even warier of stocks exposed to AI while VCs keep investing in AI startups": {
        "title": "投资者对涉 AI 股票愈发谨慎，风投却仍在持续加注 AI 初创公司",
        "summary": "投资者对任何沾染人工智能的股票都比以往更加警惕——可如今还有什么是不沾 AI 的呢？",
    },
    "Bitwise Launches AI Infrastructure Credit ETF for Income Exposure": {
        "title": "Bitwise 推出 AI 基础设施信用 ETF，提供收益敞口",
        "summary": "Bitwise Asset Management 与 Janus Henderson Investors 于 2026 年 12 月 11 日推出 Bitwise Janus Henderson AI 基础设施信用 ETF，让投资者通过交易所交易的方式参与为 AI 建设提供债务融资。根据发布公告，这只主动管理型基金已在 NYSE Arca 上市，代码 JBAI，总费率 0.59%，目标是在获取收益。",
    },
    "Google DeepMind Tests Millisecond Grid Tools on Synthetic Networks": {
        "title": "Google DeepMind 在合成电网上测试毫秒级电网工具",
        "summary": "Google DeepMind 称，两个新的研究模型能在毫秒级识别出缓解输电线路过载的设置，利用的是电网上已安装的设备。2026 年 12 月 11 日发布的 CANOS-PST 与 CANOS-Switch，是在仿照美国真实输电系统建模的合成电网上进行的仿真测试，而非在真实电网运行中测试。",
    },
    "AI Is Changing How Enterprises Should Measure Productivity": {
        "title": "AI 正在改变企业衡量生产力的方式",
        "summary": "贝恩公司（Bain & Co.）估计，受 AI 影响，全球可能有 4.7 万亿美元利润被创造、转移或蒸发。这给组织带来巨大机遇，但许多企业可能用错了衡量标尺。关于 AI 生产力的讨论，很大一部分仍围着节省的工时、自动化的任务，以及员工能多干多少活打转。",
    },
    "Jensen Huang had another bad day in Congress": {
        "title": "黄仁勋在国会又碰了一鼻子灰",
        "summary": "众议员帕特·法伦（Pat Fallon）对记者说：「我不知道这算犯罪活动，还是简直不可思议的疏忽。总之没有一点好事。」",
    },
    "Sex, drugs, and security clearances: The trouble with nationalizing AI": {
        "title": "性、毒品与安全许可：AI「国有化」的麻烦",
        "summary": "美国官员正在探讨对 AI 实施「软性国有化」，但外国国籍、吸毒史与非传统生活方式，可能让硅谷一些最受追捧的前沿 AI 研究员的安全审查变得复杂。",
    },
    "SpaceX-inspired heat pump startup raises $320M to cool data centers": {
        "title": "受 SpaceX 启发的热泵初创公司融资 3.2 亿美元，为数据中心降温",
        "summary": "热泵初创公司 Karman Industries 在转向数据中心冷却业务后，拿到了一笔高达 3.2 亿美元的 B 轮融资。",
    },
    "OpenAI's first usage figures show that a tiny slice of heavy users is driving AI's real resource load": {
        "title": "OpenAI 首份用量数据显示，极少数重度用户撑起了 AI 的真实资源负载",
        "summary": "OpenAI 首次公布的详细用量数据显示出巨大差距：一次典型的 ChatGPT 或 Codex 请求耗电 0.33 瓦时，但要求最高的 10% 用户把平均值推高到 2.9 瓦时。这些数据不含 API 流量与预训练，OpenAI 也尚未公布全公司总量。",
    },
    "The Hidden Cost of AI Data Centers No One Talks About": {
        "title": "没人谈论的 AI 数据中心隐性成本",
        "summary": "随着 AI 与其他计算密集型应用推动前所未有的能源需求，数据中心圈地正在加速。据高盛大宗商品研究部门预测，受 AI 基础设施扩建推动，美国数据中心电力需求将从 2025 年的 31 吉瓦增至 2027 年的 66 吉瓦，翻一番以上。",
    },
    "Teleport Turns Cargo Cameras Into Real-Time Conveyor Safety Alerts": {
        "title": "Teleport 把货运摄像头变成实时传送带安全预警",
        "summary": "在吉隆坡附近的一个货运枢纽，现有摄像头可标记包裹滞留与人员违规进入传送带区域，而无需主管盯着每一路画面。",
    },
    "Puneet Kohli, President of Application Modernization at Rocket Software – Interview Series": {
        "title": "Rocket Software 应用现代化总裁 Puneet Kohli 访谈",
        "summary": "Puneet Kohli 现任 Rocket Software 应用现代化总裁。他于 2018 年以质量与 DevOps 副总裁身份加入公司，2023 年成为应用现代化业务部总裁。他曾领导质量、DevOps 与产品工程团队，并推动包括 Rocket.Build 在内的多项计划。加入 Rocket Software 前，他曾在戴尔 EMC、RSA 与 CA 担任领导职务。",
    },
    "Databricks Unifies Enterprise Search With Instructed-Retriever-2": {
        "title": "Databricks 用 Instructed-Retriever-2 统一企业搜索",
        "summary": "Databricks 上的企业 AI 智能体现在可以用一个专用模型，在工作区资产、文档与相连的商业应用中查找证据。Databricks 于 2026 年 12 月 11 日推出 Instructed-Retriever-2，该模型已为其 Genie Agents 与 Genie One（面向企业数据的自然语言界面）中的多个搜索场景提供支撑。",
    },
    "Hitachi Forms Physical AI Cyber Defense Alliance with Sakana AI": {
        "title": "日立与 Sakana AI 结成物理 AI 网络防御联盟",
        "summary": "日立与 Sakana AI 结成战略联盟，为应用于社会基础设施与工业场景的物理 AI 开发 AI 驱动的网络防御与主权 AI 平台。该合作于 2026 年 12 月 11 日宣布，将探索由 AI 智能体调查漏洞并生成修复方案，但要求人工专家在修复应用于运营系统前予以批准。",
    },
    "Apu Pavithran, Founder and CEO of Hexnode – Interview Series": {
        "title": "Hexnode 创始人兼 CEO Apu Pavithran 访谈",
        "summary": "Apu Pavithran 是 Hexnode 的创始人兼 CEO。他有超过 15 年的企业软件与网络安全经验，带领公司从初创企业成长为服务 130 多个国家机构的企业。他还撰写关于领导力、企业 IT 与不断演进的未来的文章。Hexnode 开发用于管理设备、保护端点与控制员工访问的企业软件。",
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
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
