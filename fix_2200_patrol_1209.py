# -*- coding: utf-8 -*-
"""2026-12-09 22:00 例行巡检：人工定稿 21:00/22:00 两批新增资讯的机翻硬伤。

覆盖 19:00—22:00 入库的 32 条 NLLB 机翻新条目（另 4 条为软件版本号/工具
标识符按原文保留）。NLLB-200 主要问题：专名误译（Meta→测试、Hochul→高考、
Reflection Robotics→反射机器人、Dragos→拉格斯）、数字误译（$5M→5 亿美元）、
术语误译（fine-tuning→错误调整、guardrails→护卫轨、human-in-the-loop→人身环节）
及病句。逐条定稿后写覆盖表并回写 news.json、重生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Transpower to Own Makarewa Substation for Planned Southland AI Campus": {
        "title": "Transpower 将为拟建的南地 AI 园区拥有马卡雷瓦变电站",
        "summary": "Datagrid 已为其拟建的南地（Southland）AI 数据中心园区的电网接入签订合同，与 Transpower 签署了在马卡雷瓦（Makarewa）新建变电站的开发协议。2026 年 12 月 9 日的公告显示，该园区 IT 负载约 300MW，最大总电力需求最高 350MW，Transpower 的现场建设计划于 2027 年初启动。该电网协议仍待更大规模的项目决策落地。",
    },
    "Hochul Draft Proposes 516 New York Regulatory Changes After AI Review": {
        "title": "霍楚尔草案拟在 AI 审查后推动纽约州 516 项监管变更",
        "summary": "据 The Verge 2026 年 12 月 9 日报道，纽约州长凯西·霍楚尔（Kathy Hochul）办公室分享的一份文件草案概述了 42 个州机构的 516 项拟议监管变更，此前州法规已由 AI 协助审查。这些项目均为提案而非已完成的改革，草案本身并未改变居民或企业面临的法律义务。卫生、劳工和金融服务等部门均在覆盖范围内。",
    },
    "Why Market Research Must Catch Up to the Speed of AI-Driven Consumer Behavior": {
        "title": "为何市场研究必须跟上 AI 驱动的消费者行为速度",
        "summary": "人工智能在日常生活各个层面的主流化采纳正在飞速演进，市场研究人员几乎难以跟上 AI 驱动的消费者行为变化速度。迄今为止，市场研究行业的演进表现为引入使用 AI 进行主持、自动化或分析的研究平台，包括 Qualtrics、Quantilop 和 Remesh 等公司。",
    },
    "Reflection Robotics Reveals RM-1 for Precision Electronics Assembly": {
        "title": "Reflection Robotics 发布 RM-1，用于精密电子装配",
        "summary": "据 TechCrunch 2026 年 12 月 9 日报道，Reflection Robotics 发布了其首个机器人基础模型 RM-1，面向希望在现有机械臂上实现精密电子装配自动化的制造商。这家初创公司表示，该模型经过简短演示即可学会分拣、紧固等任务，目前正与多家大型制造商合作，推动 RM-1 进入其生产线。",
    },
    "New York governor says she made ‘over 500’ reforms with the help of AI": {
        "title": "纽约州长称在 AI 帮助下完成了「500 多项」改革",
        "summary": "纽约州长凯西·霍楚尔（Kathy Hochul）周三宣布，在数十个州机构推进数百项监管改革与调整，这是借助人工智能削减繁文缛节的大规模行动的一部分，未来还将有更多调整。在提交给 The Verge 的一份文件草案中，霍楚尔办公室列出了 42 个州机构的 516 项拟议监管变更，涉及州务、卫生、劳工、交通、金融服务等部门，以及州博彩委员会和大麻管理局，目标是她所称的过时规定和繁重费用。",
    },
    "Huma Plans Abu Dhabi Headquarters and Backs UAE AI Venture NARVO": {
        "title": "Huma 计划在阿布扎比设立总部并投资阿联酋 AI 初创公司 NARVO",
        "summary": "Huma 计划在阿布扎比全球市场（ADGM）设立国际总部，并表示 NARVO 将是其扩张过程中在阿联酋科技公司的首笔投资。",
    },
    "Reflection Robotics’ new model aims to one-shot electronics manufacturing": {
        "title": "Reflection Robotics 的新模型瞄准「一次成型」电子产品制造",
        "summary": "实体 AI 正处在 hype 高涨的季节，但 Reflection Robotics 选择了更低调的路径。该团队于 7 月完成 1200 万美元种子轮融资，由 Cota Capital 与 Fusion Fund 联合领投，计划训练一个深度学习模型，使其能被快速教会执行精确任务。",
    },
    "MIT Plans On-Premises Google Quantum Computer for Shared Research": {
        "title": "MIT 计划在校内部署 Google 量子计算机供共享研究",
        "summary": "MIT 与 Google Quantum AI 计划在 MIT 即将建成的量子系统实验室安装一台 Google 量子计算机，供 MIT 及其他合资格机构的研究人员专用本地访问。MIT 于 2026 年 12 月 9 日宣布该协议，系统预计在 2028 年实验室开放时投入研究使用；安装与调试仍属后续工作。",
    },
    "Tech Mahindra and HPE Plan Industry-Specific Agentic AI Systems": {
        "title": "Tech Mahindra 与 HPE 计划打造行业专用智能体 AI 系统",
        "summary": "Tech Mahindra 与 HPE 将为企业开发行业专用智能体 AI 系统，从计划中的制造业参考方案以及潜在的电信应用起步。Tech Mahindra 于 2026 年 12 月 9 日宣布这项合作，交付方案旨在对照每位客户的业务关键绩效指标（KPI）衡量运营成效。",
    },
    "The Ex-Bot Saved Me From Hitting Up My Ex—and Annoying My Friends": {
        "title": "「前任机器人」阻止我联系前任——也让我朋友不胜其扰",
        "summary": "这个故意表现粗鲁的聊天机器人，目的是阻止你联系前任。它真能帮我放下过去吗？",
    },
    "How Uber Tests Whether Agent Skills Improve Results": {
        "title": "Uber 如何测试智能体技能是否真的改善结果",
        "summary": "Uber 工程团队最近介绍了他们如何测试智能体技能是否改善结果：在隔离环境中用相同提示分别运行带技能与不带技能的版本，再由裁判在不知哪次使用了技能的情况下挑选更好的答案。Uber 还会测试删去技能部分内容的版本，观察随着模型变化哪些指令仍然有效。",
    },
    "Google Releases Gemini 4 Live and Live Translate With 0.39s Voice Latency": {
        "title": "Google 发布 Gemini 4 Live 与 Live Translate，语音延迟 0.39 秒",
        "summary": "Google DeepMind 发布 Gemini 4 Live 和 Gemini 4 Live Translate。Gemini 4 Live 是一个实时语音模型，能在单次流式会话中同时听、看和说。Google 称其首段音频延迟仅 0.39 秒，比 Gemini 3.8 Live 快三倍以上。Gemini 4 Live Translate 则是支持 70 多种语言语音到语音翻译的姊妹模型。两者均在 Gemini Live API 上线，token 价格不变。要点：128K 输入上下文（131,072 tokens）、64K 输出；仅在 Google 云端通过 WebSocket 运行，不开放权重；客户端可为手机、浏览器、耳机或智能眼镜。Artificial Analysis 语音到语音指数得分 84.7，总榜第四；首段音频 0.39 秒为该指数 80 分以上模型中最快；τ-Voice 得分 75.0%，落后于 Phonic 1.1（High）的 82.8%。",
    },
    "MIT to site a Google quantum computer at its new Quantum Systems Laboratory": {
        "title": "MIT 将在新量子系统实验室部署 Google 量子计算机",
        "summary": "量子计算有潜力推动生命科学、医学、材料开发和能源技术等诸多领域，而本地访问量子硬件对于探索其科学与实际应用至关重要。在迈向下计算前沿的跃迁中，MIT 与 Google Quantum AI 宣布，MIT 量子系统实验室将成为先进 Google 量子计算系统的首个本地部署站点，使 MIT 及其他合资格机构的研究人员在应对紧迫挑战时能够使用量子研究能力。这是 MIT 首次聘请外部供应商在本地部署量子计算系统。",
    },
    "Unosquare Acquires Next Reason to Add AI Agent Identity Controls": {
        "title": "Unosquare 收购 Next Reason，补强 AI 智能体身份管控",
        "summary": "Unosquare 于 2026 年 12 月 9 日宣布收购总部位于俄勒冈州波特兰的客户身份与访问管理（CIAM）专业公司 Next Reason。该交易将 Next Reason 的客户身份专长与托管运营能力，同 Unosquare 的 AI 工程能力结合，联合团队将构建管控机制，约束 AI 智能体可访问和可执行的操作。",
    },
    "AI Revisits A Journal of the Plague Year": {
        "title": "AI 重访《瘟疫年纪事》",
        "summary": "在《瘟疫年纪事》中，丹尼尔·笛福描述了 17 世纪伦敦的机会主义者——欺压惊恐民众的江湖郎中与预言者：「他们跑向占卜师、女巫和各种骗子，想知道自己会怎样；这些人喂养他们的恐惧，让他们始终处于警觉和清醒之中，故意欺骗他们、掏空他们的口袋。」整个 2026 年我常常想起这段描述，尤其是在讨论与新工作合作的时候。",
    },
    "Synthesia Launches Free Detector for Its AI-Generated Videos": {
        "title": "Synthesia 推出免费检测器，识别其 AI 生成视频",
        "summary": "Synthesia 推出一款免费 AI 视频检测器，任何人无需账户即可上传片段，检查其是否带有该公司平台生成的证据。2026 年 12 月 9 日发布的版本还包含面向开发者的视频验证 API，但这两款工具仅限于识别 Synthesia 自身的标记，无法判断视频是否由其他 AI 系统生成。网页检测器支持 MP4、MOV 和 WebM 文件。",
    },
    "5 Fine-Tuning Mistakes That Waste Your GPU Budget": {
        "title": "5 个浪费 GPU 预算的微调常见错误",
        "summary": "本文中，你将了解五个常见的微调错误，它们会浪费 GPU 时间与预算，并通过简短代码示例学习如何发现并避免每一个错误。",
    },
    "FBI Says ARTEX Attacks Can Exfiltrate Data in Under Three Hours": {
        "title": "FBI 称 ARTEX 攻击可在三小时内完成数据外泄",
        "summary": "据 CNBC 2026 年 12 月 9 日报道，FBI 已观察到涉及 ARTEX 渗透测试框架的攻击在三小时内即可实现数据外泄，将过去可能需要数周甚至数月的活动大幅压缩。FBI 网络行动副助理总监 Jason Bilnoski 在 2026 年 12 月 8 日接受采访时作出上述表态，并敦促组织采用机器速度的防御，称人类团队无法跟上自动化攻击的节奏。",
    },
    "Zscaler Launches Tools to Investigate and Control Enterprise AI Agents": {
        "title": "Zscaler 推出调查与管控企业 AI 智能体的工具",
        "summary": "2026 年 12 月 9 日，Zscaler 为其 AI 安全平台推出六项新增功能，部署 AI 智能体的企业由此获得了重建事件经过和阻止恶意操作的工具。该版本在端点与云环境中结合了活动回放、端点管控和内容检查能力。",
    },
    "Meta AI Releases Muse Ember 1.1: 30% Cheaper Small Model Built for Agent Subtasks": {
        "title": "Meta AI 发布 Muse Ember 1.1：价格降低 30%、面向智能体子任务的小型模型",
        "summary": "Meta 刚刚发布 Muse Ember 1.1，这是 Muse 家族最小模型 Muse Ember 1.0 的更新版。Muse Ember 1.1 是 Meta 专有的多模态推理模型，面向重复的智能体任务。Meta 称它在智能体、编码和多模态测试中得分更高，而每项任务成本约为一半。标价降低 30%，至每百万输入 token 0.07 美元；1.0 版本的长提示附加费被取消。要点：参数规模未披露，100 万 token 上下文、最多 512K 输出 token；仅通过 Meta 托管 API 提供，不开放权重，无法在本地 GPU、笔记本或手机部署。Meta 表格中 12 项指标有 11 项领先 Claude Haiku 5.5 和 GPT-6 Luna；最佳成绩为 Terminal-Bench 4.1-AA 54.0 分，对比 Claude Haiku 5.5 为 33.3 分；最差为 FrontierCode 2.0.1-AA 29.7 分，落后于 Claude Haiku 5.5 的 34.9 分。",
    },
    "Lensing brings AI agents to ERP with a sandboxed approach to automation": {
        "title": "Lensing 以沙盒式自动化将 AI 智能体引入 ERP",
        "summary": "AI 原生企业资源规划（ERP）软件开发商 Lensing Inc. 今日推出对话式界面、自然语言仪表板创建功能，以及七个旨在自动化日常财务操作的 AI 智能体，同时让财务团队掌控哪些内容会被记入公司账目。",
    },
    "AI sales agent startup Gojiberry raises $4M after hitting $5M in recurring revenue": {
        "title": "AI 销售智能体初创公司 Gojiberry 年经常性收入达 500 万美元后融资 400 万美元",
        "summary": "销售拓客初创公司 Gojiberry 为小型 B2B 销售团队提供 AI 智能体。该公司今日宣布完成 400 万美元新融资，用于在美股市场扩大业务。",
    },
    "Lumana Completes Initial AI Agent Integration with BLAZE VMS": {
        "title": "Lumana 完成与 BLAZE VMS 的初步 AI 智能体集成",
        "summary": "Lumana 完成初步集成，将基于 AI 的安全、安保和运营告警接入韩华视觉（Hanwha Vision）的 BLAZE 视频管理系统（VMS），使操作员能在同一控制台查看并采取行动。公司于 2026 年 12 月 9 日宣布该集成，并计划于 2027 年第一季度正式发布。此次工作将 Lumana 的 AI 视频分析专门对接 BLAZE VMS 1.3.21 版本，旨在为 BLAZE 部署环境带来持续 AI 监控，同时保留既有的操作流程和硬件设备。",
    },
    "Calyx Raises $10M Series B to Expand AI Poultry Supply Planning": {
        "title": "Calyx 完成 1000 万美元 B 轮融资，扩展 AI 家禽供应规划平台",
        "summary": "Calyx 完成 1000 万美元 B 轮融资，用于扩展其 AI 平台——该平台让家禽一体化企业在收获前 10 天即可掌握鸡群供应情况。在 2026 年 12 月 9 日的公告中，公司表示这笔资金将加速全球部署，并扩大客户支持与物流能力。WI Harper Group 与 PIDC 联合领投，其他现有及战略投资方跟投。",
    },
    "Dragos Details TURNTAG ICS Malware and LLM-Assisted STRUVITE Group": {
        "title": "Dragos 详解 TURNTAG 工控恶意软件与借助 LLM 的 STRUVITE 组织",
        "summary": "Dragos 于 2026 年 12 月 9 日公开披露 TURNTAG，将其列为第十种已知的工业控制系统（ICS）恶意软件，并指出 STRUVITE 组织是 7 月两轮针对暴露在互联网工业控制器的攻击浪潮幕后黑手。该恶意软件既不需要漏洞利用也不需要凭据即可覆盖可达设备上的数值，因此后果更多取决于控制器周边的流程与防护措施，而非代码本身的复杂度。",
    },
    "Genedata and HighRes Expand Partnership to Connect AI and Lab Workflows": {
        "title": "Genedata 与 HighRes 扩大合作，打通 AI 与实验室工作流",
        "summary": "Genedata 与 HighRes 扩大合作，将 AI 支持的实验设计与自动化实验室执行相连接，目标是为生物制药研发构建持续学习闭环。完整的「自动驾驶实验室」架构仍是双方的目标，不过目前已与生物制药机构开展多个联合项目。",
    },
    "Artprice Opens Beta Visual Search to Subscribers Worldwide": {
        "title": "Artprice 向全球订阅用户开放测试版视觉搜索",
        "summary": "Artprice 订阅用户现可通过视觉搜索上传图片，检索相关艺术品及其市场数据，该功能处于测试阶段。Artmarket.com 于 2026 年 12 月 9 日宣布该服务全球上线，为收藏家和艺术专业人士在不知道艺术家姓名或作品标题时提供以图搜图的途径。上线期间，所有订阅均免费包含该功能。",
    },
    "Familiar Adapts Text AI to Listen While It Speaks": {
        "title": "Familiar 让文本 AI 在说话时也能听",
        "summary": "Familiar 表示，其方案允许语音模型在来电者插入纠正或新问题时，动态改变正在说出的内容。",
    },
    "Alice Benchmark Shows the Trade-Off Behind AI Guardrails": {
        "title": "Alice 基准揭示 AI 护栏背后的取舍",
        "summary": "一项由厂商运行的基准测试，在统一测试设置下比较了不同 AI 护栏的漏报攻击与误报情况。",
    },
    "Human-in-the-Loop Is a Training Signal, Not Just a Safety Gate": {
        "title": "「人在回路」是训练信号，而不只是安全闸门",
        "summary": "企业正急于部署 AI 智能体，其中不少项目举步维艰。Gartner 预计到 2027 年底，超过 40% 的智能体 AI 项目将被取消，原因包括成本上升、业务价值不清和风险控制不足。针对风险控制问题，常见的解决办法是引入人工环节：智能体起草，人类批准，工作继续推进。这合乎逻辑，但它把人当作一道只负责发现错误的闸门。",
    },
    "The Malware Iran Used to Hack US Water Utilities Was Disruptive, Simple, and Likely AI-Coded": {
        "title": "伊朗用于攻击美国水利设施的恶意软件破坏力强、技术简单，且可能由 AI 编写",
        "summary": "安全公司 Dragos 发现了 Turntag 恶意软件。它并不复杂，却在伊朗针对美国一百多家水利设施的黑客行动中造成了严重破坏。",
    },
    "This tiny pink gadget from Amazon listened to my conversations for four days, and everyone else’s, too": {
        "title": "亚马逊这款粉色小装置偷听了我和所有人的对话，长达四天",
        "summary": "亚马逊的 Bee Eclipse 是一款始终开启的 AI 设备，延续了那类威胁隐私的小工具令人不安的涌入趋势。",
    },
    "New Data Center Demos an Energy-Saving Mode": {
        "title": "新数据中心展示节能模式",
        "summary": "当电网运营商急于满足 AI 数据中心暴涨的用电需求时，有一座数据中心反其道而行之：按电网的需求来建设。这座 96 兆瓦的设施预计 2027 年初投运，收到电网紧张信号时将自动降低用电量，而且方式颇为新颖——不是切换到现场备用电源，而是放慢、暂停和推迟计算工作负载。这一策略与全球其他所有 AI 数据中心截然相反：它们的存在就是为了以尽可能多的电力每秒生成尽可能多的 AI token。放慢速度通常不具备商业可行性，因此数据中心正迅速成为电网规模最大、最缺乏灵活性的电力负荷。",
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
        print("[fix_2200_1209] 已更新覆盖表:", os.path.basename(path), "改动", changed, "条")

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        vals = FINAL.get(it.get("title"))
        if not vals:
            continue
        it["title_zh"] = vals["title"]
        it["summary_zh"] = vals["summary"]
        it["translated"] = True
        it["method"] = "manual_patrol_2200_1209"
        hit += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_2200_1209] 已回写数据 %d 条，覆盖表 %d 条" % (hit, len(FINAL)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
