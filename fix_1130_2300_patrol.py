# -*- coding: utf-8 -*-
"""2026-11-30 23:00 例行巡检：修复本轮新增条目的 NLLB 机翻缺陷。

本轮启动首轮抓取净增 25 条，其中多条出现品牌误译（Apple→果、Commvault→康沃尔特、
Keppel→凯 ppel、Informatica→信息学、Scanner→扫描仪、Deloitte→德洛伊特）、
术语错译（A round→A 系列、Fleet Intelligence→机队情报、Sheets→页面）和残句
（「从太空崩」）。沿用既有策略：只人工定稿本轮条目，并写入 data JSON + 代码层
覆盖表，保证下一轮调度不会被同引擎重译覆盖回去。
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
    "Anthropic pauses frontier model releases and shifts over 100 staff to safety as Amodei pushes for AI legislation": (
        "Anthropic 暂停前沿模型发布，将 100 多名员工转岗安全团队，Amodei 推动 AI 立法",
        "Anthropic 将下一代模型的预训练至少推迟六周，并把 100 多名员工重新分配到安全团队。"
        "与此同时，CEO 达里奥·阿莫迪（Dario Amodei）正在推动一项具有约束力的 AI 法律，"
        "赋予政府阻止模型发布的权力，并设置 60 至 90 天的强制等待期，以防出现递归式自我改进。",
    ),
    "What the Rise of Agent Wranglers and the “Tragic” Quadrant Reveal About AI Governance": (
        "「智能体驯化师」的兴起与「悲剧象限」对 AI 治理有何启示",
        "作者近期参加一场投资者峰会，听到多位 CEO 谈论如何部署 AI；令他印象最深的是一个汽车维修店的案例。"
        "该店最大的瓶颈之一是出具估价单：需要有人查看车损、判断哪些部件需要维修或更换，"
        "再手工整理出客户期望的详细报价。这个例子说明，AI 治理的关键往往落在具体业务流程的落地环节。",
    ),
    "OpenAI says Apple is trying to crush its hardware ambitions": (
        "OpenAI 称 Apple 正试图扼杀其硬件雄心",
        "OpenAI 对 Apple 提起新的法律诉讼，指控这家科技巨头窃取其商业机密、阻断其接触硬件供应商，"
        "试图「用一切可用的手段进行不正当竞争」。这家 ChatGPT 开发商周五在加州法院提交诉状，"
        "回击 iPhone 制造商今年夏天对 AI 实验室窃取高度机密信息的指控。这场不断升级的法律战将进一步恶化两家硅谷公司的关系——"
        "仅在两年前，它们还达成过把 ChatGPT 嵌入 iPhone 的合作。",
    ),
    "Apple Adds Publisher Reporting to Siri AI Through Commercial Deals": (
        "Apple 通过商业合作为 Siri AI 引入出版商报道内容",
        "Apple 于 2026 年 11 月 30 日宣布与新闻出版商达成商业合作，"
        "把过往及实时报道引入 Siri AI 的广泛世界知识回答，用于回应通用信息类请求。"
        "这款由 Apple Intelligence 驱动的助手将引用多个国家的精选出版物，并附上指向原始报道的来源链接。",
    ),
    "Why ‘AI Slop’ Beats Humans for Engagement on LinkedIn": (
        "为何「AI 垃圾内容」在 LinkedIn 上的互动表现胜过人类",
        "卡内基梅隆大学牵头的一项新研究得出一个略反直觉的结论：在 LinkedIn 上，"
        "经 AI 增强的帖子在评论、点赞和互动方面明显优于同等的人类帖子。"
        "之所以说反直觉，是因为近期大量研究都在描述「AI 厌恶」——人们对可识别的 AI 生成内容日益反感，"
        "这类内容被统称为「AI slop」。",
    ),
    "Export Control on the Honor System: Why AI Chips Must Prove Where They Are and Who Is Using Them": (
        "靠「君子协定」执行的出口管制：为何 AI 芯片必须证明自身位置与使用者",
        "华盛顿终于找到了漏洞所在。11 月 16 日，美国商务部工业与安全局宣布，"
        "对运往新加坡、马来西亚、泰国、印度尼西亚和巴西的先进 AI 芯片实施新的许可要求，11 月 19 日生效。"
        "该规则还针对把大量算力出租给包括中国在内的受限国家客户的海外数据中心，以及使用美国技术的数据中心运营商。",
    ),
    "NVIDIA Expands GPU Location Checks and Export-Control Oversight": (
        "NVIDIA 扩大 GPU 位置核验与出口管制合规监督",
        "NVIDIA 于 2026 年 11 月 30 日宣布扩大国家安全与出口管制合规计划，"
        "包括对非美国 Neocloud 供应商提出 GPU 身份与位置要求、在全球实施新的远程访问规则，以及三项高管调整。"
        "公司称，目前已有超过 10 万块数据中心 GPU 纳入 Fleet Intelligence 覆盖范围。"
        "对非美国地区的供应商，NVIDIA 将要求接入 Fleet Intelligence，并开展客户现场核查。",
    ),
    "Clearing an accused author took early drafts, emails, and interviews after an AI detector got it wrong": (
        "AI 检测器误判后，作家靠早期草稿、邮件和采访自证清白",
        "《大西洋月刊》刊文指控作家辛巴拉斯·昆迪泽扎（Simbarashe Kundizeza）的作品由 AI 生成后，"
        "凯恩奖委员会展开调查并为其澄清。委员会并未依赖 Pangram 等 AI 检测工具，"
        "而是核查元数据、早期草稿的时间戳和往来邮件，以确认作品确由本人撰写。"
        "昆迪泽扎表示，这一过程实际上颠倒了举证责任，迫使他证明自己没有使用 AI。",
    ),
    "This startup uses AI to predict building and bridge collapses from space": (
        "这家初创公司用 AI 从太空预测建筑与桥梁倒塌",
        "Caelus Space 利用 AI 与卫星图像检测微小的结构位移。",
    ),
    "Anthropic to Test 14-Day Wait Before New Models Help Improve Future AI": (
        "Anthropic 将试点新模型 14 天等待期，再用于改进未来 AI",
        "Anthropic CEO 达里奥·阿莫迪于 2026 年 11 月 30 日在《我们必须为前沿踩刹车》第二部分中宣布，"
        "公司将试行 14 天等待期：新训练出的前沿模型先搁置，之后才用于旨在改进未来 AI 的研究。"
        "阿莫迪表示，这一暂停可避免最紧密的递归自我改进循环——新模型立即开始改进其继任者——"
        "并让人类研究人员有更多时间在系统参与下一轮迭代前对其进行研究。该承诺仍属试验性质，Anthropic 可能延长等待期并公布更新。",
    ),
    "Next-gen CPU startup Nuvacore hits $2.2B valuation": (
        "下一代 CPU 初创公司 Nuvacore 估值达 22 亿美元",
        "这家成立仅八个月的初创公司完成由 Coatue 领投的 2 亿美元 A 轮融资。",
    ),
    "Scanner launches anomaly detection of threats across log analysis at scale": (
        "Scanner 推出面向大规模日志分析的威胁异常检测",
        "旧金山初创公司 Scanner Inc. 是提供快速日志分析的安全数据平台。"
        "公司今天宣布推出 Anomaly Detection——一款面向企业、基于 AI 的威胁检测工具。"
        "业界此前已能实现基线检测，例如标记偏离常态的用户行为。",
    ),
    "HPE modernizes Nonstop systems and adds real-time analytics": (
        "HPE 升级 Nonstop 系统并加入实时分析能力",
        "慧与科技（HPE）今天发布 Nonstop 容错计算平台的三款新型号，"
        "在保持与现有应用兼容的同时，更新了这一已有数十年历史产品线的硬件、网络与存储基础设施。"
        "新推出的 HPE Nonstop Compute T40 X6、T50 X6 和 T90 X6 系统基于英特尔处理器。",
    ),
    "China Sets Export Controls on Legged Robots and AI Software": (
        "中国对足式机器人及 AI 软件实施出口管制",
        "中国商务部和海关总署于 2026 年 11 月 30 日宣布，"
        "对特定足式机器人、高扭矩一体化关节及相关软件与技术实施出口许可管制。"
        "经国务院批准的 2026 年第 63 号公告将于 2026 年 12 月 29 日生效。"
        "该措施并非对所有商业上被称为人形机器人的产品一刀切，而是将足式机器人定义为使用一条或多条腿移动的移动机器人。",
    ),
    "Product Teams Say AI Saves Time, but Few Report Clearer Roadmaps": (
        "产品团队称 AI 节省了时间，但很少有人表示路线图更清晰",
        "一项对 244 名产品专业人士的调查显示，近 60% 的受访者表示在重复性任务上节省了时间，"
        "但只有 12% 表示产品路线图变得更清晰或更准确。",
    ),
    "Extra Perk Will Judge AI-Assisted Games by What Players Can Play": (
        "游戏发行商 Extra Perk 将以玩家实际可玩内容评判 AI 辅助游戏",
        "这家新成立的游戏发行商不对 AI 生成内容设置下限或上限，"
        "准入门槛是提供可玩的原型，并承诺对已发行游戏作出披露。",
    ),
    "AI Creativity in 2027: Artists Will Demand Tools They Can Direct": (
        "2027 年的 AI 创造力：艺术家将要求工具「听自己指挥」",
        "客户喜欢这张图，随后要求挪动人物、保留光线、更换字体、其余部分保持不变——"
        "正是在这一刻，一个漂亮的输出才显出它能否进入真正的工作流程。"
        "对 2027 年的艺术家而言，生成之后的控制力将与生成之时的惊喜同样重要。"
        "真正有价值的工具会让创作者保留某项决定、改动另一项，并通过连续修订让作品始终属于自己的表达。",
    ),
    "Your SEO Strategy Is Working. So Why Can’t AI Find You?": (
        "你的 SEO 策略奏效了，那为什么 AI 找不到你？",
        "几十年来，数字营销的目标相对简单：被看见、被找到。"
        "企业投入搜索引擎优化（SEO）、研究关键词、建设反向链接、优化网站，并制作有助于提升 Google 排名的内容。"
        "这套方法曾经奏效，如今却出了问题：你的公司可以在搜索结果中排名靠前，却对 AI 完全隐形。"
        "人们发现公司、产品、服务和专业能力的方式正在改变。",
    ),
    "Amazon launches AI-native Docs, Sheets, and Slides to challenge Microsoft and Google": (
        "Amazon 推出 AI 原生文档、表格与幻灯片，挑战 Microsoft 和 Google",
        "Microsoft 与 Google 在生产力领域迎来了新对手：周一，亚马逊云科技（AWS）宣布更新其智能体 AI 工作空间 AWS Quick，"
        "带来一套全新的 AI 驱动生产力应用。",
    ),
    "Informatica Brings Governed Data Tools to AWS Agent Workflows": (
        "Informatica 将受治理的数据工具带入 AWS 智能体工作流",
        "2026 年 11 月 30 日，Salesforce 旗下的 Informatica 在拉斯维加斯 AWS re:Invent 上宣布四项 AWS 更新，"
        "把数据治理、元数据与管道创建能力引入用于构建和部署 AI 智能体的服务。"
        "AWS Quick 插件、扩展的模型上下文协议（MCP）服务器以及位于印度的新云交付节点已正式可用；"
        "Kiro 集成与面向共享 Amazon Redshift 集群的独立云数据集成能力仍处于预览阶段。",
    ),
    "Commvault adds ransomware detection and AI agent access to Clumio CloudRecover for AWS": (
        "Commvault 为 AWS 版 Clumio CloudRecover 增加勒索软件检测与 AI 智能体访问",
        "数据保护厂商 Commvault Systems Inc. 今天在拉斯维加斯 AWS re:Invent 大会上宣布，"
        "为其面向 Amazon Web Services 环境的全托管云原生恢复服务 Clumio CloudRecover 推出新功能。"
        "其中一项新功能 Clumio CloudRecover ThreatDetect 用于分析备份，识别勒索软件迹象。",
    ),
    "Keppel Breaks Ground on Its First South Korean AI Data Center": (
        "Keppel 启动其首个韩国 AI 数据中心建设",
        "Keppel 于 2026 年 11 月 30 日表示，近期已为其首个韩国数据中心动工。"
        "该项目位于首尔都市圈内的安山，是一座 60 兆瓦、面向 AI 的设施，"
        "旨在承载不断增长的 AI 与云工作负载，计划于 2030 年投入使用。"
        "项目由 Keppel 第三只私募数据中心基金 Keppel Data Centre Fund III 持有，该基金投资于亚太地区。",
    ),
    "Deloitte Deploys AWS-Trained Engineers to Modernize Systems for AI": (
        "德勤部署经 AWS 培训的工程师，为企业 AI 现代化系统",
        "德勤于 2026 年 11 月 30 日宣布扩大与亚马逊云科技（AWS）的合作，"
        "目标是解决让企业 AI 难以规模化的老旧核心系统与数据碎片化问题。"
        "该计划将区域行业、AI 与数据加速器，同嵌入客户团队的 AWS 认证工程师结合起来："
        "「前置部署工程」提供驻场工程师，德勤的行业解决方案工作室则负责把加速器推广到更多地区。",
    ),
    "Amazon launches AI office apps to challenge Microsoft and Google": (
        "Amazon 推出 AI 办公应用，挑战 Microsoft 和 Google",
        "Amazon 推出一套新的办公应用，涵盖文档、电子表格和幻灯片，"
        "意在挑战 Microsoft 365 与 Google Workspace。亚马逊云科技（AWS）周一发布的 Quick Docs、Quick Sheets 和 Quick Slides，"
        "专门为人与智能体在云端协同而设计；Amazon 认为，传统应用（如 Microsoft Word 和 PowerPoint）中的 AI 只是「外挂式体验」。",
    ),
}


def put_override(path, key, value):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    d[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def upsert_py_dict(src, dict_name, mapping):
    """在 manual_overrides.py 的指定字典中插入/替换条目（保持字典结构）。"""
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        pat = re.compile(r"^\s*'" + re.escape(en) + r"'.*$", re.M)
        body = pat.sub("", body)
    additions = ""
    for en, zh in mapping.items():
        additions += "\n    %r: %r," % (en, zh)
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

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES",
                             {en: zh_t for en, (zh_t, _) in FIXES.items()})
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES",
                             {en: zh_s for en, (_, zh_s) in FIXES.items()})
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    # 重新生成摘要报告，保持与网站数据一致
    import report
    report.main()

    print("[fix_1130_2300_patrol] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
