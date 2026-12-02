# -*- coding: utf-8 -*-
"""01:00 例行巡检：人工定稿本轮新增条目的机翻硬伤并写入覆盖表。

NLLB 对专有名词存在系统性硬伤，本轮（2026-12-03 01:00 抓取）典型问题：
Esker→谢谢、Narrative→叙事、Ai2→艾 2、UC Riverside→河岸、
Anthropic→人类、"推"（recommendations 误译）、Staffing.com→工作人员。com 等。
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
STAMP = "0100patrol1203"

FIX = {
    "Nvidia CEO Jensen Huang’s hearing in a word: Yikes": (
        "一句话概括 Nvidia 首席执行官黄仁勋的听证会：糟糕",
        "在长达 12 小时的闭门证词中，黄仁勋承认芯片被转移至中国。他还作证称，JD Vance 曾施压 Nvidia 董事会重新任命他。",
    ),
    "Lots of Popular Deepfake Nude Apps Are Still Available in Europe Despite Ban": (
        "尽管遭禁，欧洲仍有多款热门深度伪造裸体应用可用",
        "尽管出台了新的禁令，利用 AI 去除他人衣物的应用在欧盟境内仍可轻易获取。",
    ),
    "Ora launches with $75M to build the internet for AI agents": (
        "Ora 携 7500 万美元资金亮相，打造面向 AI 智能体的互联网",
        "致力于让现有网络适配 AI 智能体的公司 Ora 今日宣布完成 7500 万美元融资，包括由红杉资本（Sequoia）与 Index Ventures 领投的种子轮，以及由 Bessemer Venture Partners 领投的 A 轮。",
    ),
    "N8n Previews Central Skill Distribution for MCP Clients": (
        "n8n 预览面向 MCP 客户端的集中式技能分发",
        "n8n 于 2026 年 12 月 2 日宣布，「基于 MCP 的技能」（Skills over MCP）支持已进入预览阶段，并推出全新的 Skills Hub。兼容模型上下文协议（MCP）的客户端可在 n8n 中发现并加载集中管理的技能，无需为每个工具单独维护文件夹或上传文件。Skills Hub 是智能体与 n8n 助理所用技能的统一归处。",
    ),
    "Workforce Readiness Belongs in Every AI and Automation Investment Conversation": (
        "员工技能准备应纳入每一项 AI 与自动化投资决策讨论",
        "制造商正大力投资 AI 与自动化以提升生产力，但许多人忽视了决定这些投资成败的关键因素：员工队伍。他们仔细审视技术能力、实施成本与预期生产力提升，却对负责实现这些提升的员工关注少得多。这是代价高昂的疏忽。",
    ),
    "Ai2 Releases MolmoWeb 2 With Open Training Recipe for Web Agents": (
        "Ai2 发布 MolmoWeb 2，为网页智能体开放训练配方",
        "Ai2 于 2026 年 12 月 2 日发布 MolmoWeb 2，推出 40 亿、90 亿和 270 亿参数规模的视觉网页智能体，并同步开放其权重、训练数据、代码与评估工具。这些智能体可解读屏幕截图，并使用熟悉的浏览器控件在真实网站上完成多步骤任务。其开放性不止于可下载的检查点。",
    ),
    "Instagram Limits Recommendations for Unlabeled Realistic AI Content": (
        "Instagram 限制未标注的逼真 AI 内容进入推荐",
        "Instagram 于 2026 年 12 月 2 日宣布，正在推出新规：未标注的逼真 AI 生成内容将不再具备推荐资格，同时将强制性 AI 披露范围扩大到照片级真实图像。反复发布此类内容的账号还可能失去其全部内容的推荐资格。该限制仅涉及推荐资格，并不删除内容。",
    ),
    "Patrick Utz, CEO of Abstract – Interview Series": (
        "Abstract 首席执行官 Patrick Utz 访谈录",
        "Patrick Utz 是 Abstract 的首席执行官兼联合创始人。他拥有电气与计算机工程及计算机视觉研究背景，将工程领域对数据质量与测试的重视带入监管情报工作。他在 Abstract 的工作已从追踪立法变化，发展到把这些动态与法律、合规及政府事务团队所需的研究、分析和后续跟进相连接。",
    ),
    "AWS adapts its Aurora database to the demands of AI agents": (
        "AWS 调整 Aurora 数据库以适应 AI 智能体需求",
        "亚马逊云科技（AWS）正在扩展其 Aurora 关系数据库管理系统，新增功能旨在满足 AI 智能体对数据库基础设施不断变化的需求，涵盖从加速软件开发到让运营数据更易用于分析等场景。",
    ),
    "UC Riverside Will Test AI Drones to Help Dispatchers Assess Car Crashes": (
        "加州大学河滨分校将测试 AI 无人机，协助调度员评估车祸现场",
        "这笔 380 万美元的联邦拨款将支持河滨分校为期两年的测试，验证无人机画面与车辆警报能否帮助调度员更快派出合适的救援资源。",
    ),
    "Cloudflare Acquires Varlock to Secure Secrets in AI Coding Workflows": (
        "Cloudflare 收购 Varlock，保护 AI 编码工作流中的密钥",
        "Cloudflare 于 2026 年 12 月 2 日宣布，用于管理环境变量与密钥的开源工具包 Varlock 加入该公司。此次收购将 Varlock 基于模式（schema）的方法应用于一个日益突出的安全难题：让 AI 编码智能体在不暴露应用所用密钥的前提下使用应用配置。Varlock 将继续保持活跃开发、MIT 许可与厂商中立。",
    ),
    "Google Announces Georgia Data Center Campus and Energy Funding": (
        "Google 宣布佐治亚州数据中心园区及能源资助计划",
        "2026 年 12 月 2 日，Google 宣布承诺投入 170 亿美元，在佐治亚州哥伦比亚县建设新的数据中心园区，并提供电费补助与电工培训资金。公司预计将创造数千个建筑岗位和 450 个长期运营岗位。佐治亚州在 Google 能源影响基金下的拨款将增至 1500 万美元。",
    ),
    "Narrative Secures $30M to Expand AI Compliance in Regulated Markets": (
        "Narrative 融资 3000 万美元，拓展受监管市场的 AI 合规业务",
        "总部位于纽约的初创公司 Narrative 为风险与合规团队构建 AI，于 2026 年 12 月 2 日宣布累计融资 3000 万美元。该公司此前处于隐身状态，本轮由 Threshold Ventures 和 Slow Ventures 领投，计划拓展金融服务及其他高度监管市场。资金还将用于强化 Narrative 的 AI 平台与企业安全，并扩充工程及上市团队。",
    ),
    "Toptal Launches Staffing.com With AI Matching and Human Review": (
        "Toptal 推出 Staffing.com，结合 AI 匹配与人工审核",
        "Toptal 于 2026 年 12 月 2 日宣布推出 Staffing.com，称其 AI 引擎可搜索超过 370 万个自有专业档案和数亿名外部候选人，并由人类专家验证匹配结果。该服务覆盖工程、制造、零售、物流、工业运营、医疗保健及技术工种等领域。",
    ),
    "The Proof That Shook Mathematics": (
        "震动数学界的证明",
        "11 月 20 日，数学家 Levent Alpöge 宣布，他与 Anthropic 的 AI Claude 证明了黎曼猜想——数学最重要的未解难题之一。随后，一场争夺「完全由人类撰写」的竞争性证明的狂热竞赛展开，社区也投入大量咖啡与算力，验证两项数学成果。卡内基梅隆大学的 Jeremy Avigad 表示，那 48 小时将被载入史册，成为「数学史上最戏剧性的事件之一」。黎曼猜想是本世纪初克莱数学研究所提出的七大「千禧年大奖难题」之一，每个难题悬赏 100 万美元，数学家们已被它困扰数十年甚至数百年。",
    ),
    "Instagram cracks down on undisclosed realistic AI-generated content": (
        "Instagram 整治未披露的逼真 AI 生成内容",
        "该公司表示，可能被误认为真实照片的 AI 生成内容需要作出 AI 披露。",
    ),
    "Instagram bans ‘unlabeled realistic AI content’ from recommendations": (
        "Instagram 将未标注的逼真 AI 内容排除出推荐",
        "如果 Instagram 检测并限制未标注的 AI 内容，创作者将收到通知。图片：Meta。Meta 正在引入新规，帮助 Instagram 和 Facebook 用户避免在信息流中看到未明确标注的 AI 伪造内容。在今日宣布的新变化中，Meta 表示将扩大 AI 标签要求，把照片级真实图像纳入其中，同时使「未标注的逼真 AI 内容」不再具备推荐资格。新的图像标签规则与此前对 Instagram 创作者的要求并行——后者要求披露使用 AI 工具生成的任何照片级真实视频或听起来逼真的音频。",
    ),
    "Esker Unveils Natural-Language Customization for Finance AI Agents": (
        "Esker 推出面向金融 AI 智能体的自然语言定制功能",
        "Esker 于 2026 年 12 月 2 日发布 Synergy Agent Studio，该功能让财务团队可根据自身政策和工作流程定制 AI 智能体。它将 Esker 的 Synergy 智能体框架扩展到「从采购到付款」（Source-to-Pay）和「从订单到现金」（Order-to-Cash）流程，并对数据访问、授权操作及人工审批要求加以控制。在 Studio 中配置的智能体自带预置的财务知识。",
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
