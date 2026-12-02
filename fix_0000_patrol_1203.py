# -*- coding: utf-8 -*-
"""00:00 例行巡检：人工定稿本轮新增条目的机翻硬伤并写入覆盖表。

NLLB 对专有名词与惯用表达存在系统性硬伤，本轮（2026-12-03 00:00 抓取）
典型问题：Anthropic→人类、Nvidia→尼迪亚、Fish Audio→鱼音频、Motional→运动、
Deepfakes→深层次泄露、Series A→A 系列 等。人工定稿后同步写入
data/news.json 与两份 JSON 覆盖表，再由 scripts/regen_overrides.py
固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0000patrol1203"

FIX = {
    "Cycode Adds Tools to Help Engineering Teams Fix and Verify Software Vulnerabilities": (
        "Cycode 新增工具，帮助工程团队修复并验证软件漏洞",
        "Cycode 推出的新安全模块将漏洞发现与代码负责人、建议修复方案及修复后验证关联起来。其 AI 辅助测试组件目前处于私有预览阶段。",
    ),
    "AI Drug Discovery in 2027: Clinical Results Will Reset the Leaderboard": (
        "2027 年 AI 药物发现：临床结果将重塑竞争格局",
        "一个分子在屏幕上看起来很有说服力，却在实验中令人失望；它在实验室表现良好，到了患者身上又会遇到新的问题。每一步都会提出新的问题，某一阶段的成功无法回答下一阶段的问题。正因如此，2027 年将成为 AI 药物发现极具检验意义的一年：越来越多的叙事必须把计算层面的潜力与实验及临床证据连接起来。",
    ),
    "AWS and Anthropic bring frontier AI to customers’ on-premises environments": (
        "AWS 与 Anthropic 将前沿 AI 带入客户的本地环境",
        "亚马逊云科技（AWS）与 Anthropic 正在扩展双方长期合作，推出一项新服务，使客户能够通过 AWS AI Factories 在自己的数据中心内部本地运行人工智能模型。",
    ),
    "Motional Opens Commercial Rider-Only Robotaxi Service in Las Vegas": (
        "Motional 在拉斯维加斯开通仅限乘客的商业无人驾驶出租车服务",
        "Motional 于 2026 年 12 月 2 日在拉斯维加斯的 Uber 网络上推出全无人驾驶商业出租车（robotaxi）服务，乘客可乘坐全电动 IONIQ 5 车辆，车内无安全员。Motional 宣布，该服务覆盖拉斯维加斯大道赌场接送区、市中心娱乐餐饮场所，以及购物与社区区域。",
    ),
    "OpenAI just dropped the cost of Dots by $80 a month": (
        "OpenAI 将 Dots 每月费用下调 80 美元",
        "截图显示即将登陆 OpenAI Dots 的新活动追踪器。OpenAI 宣布，其 Dots AI 智能体从即日起向 ChatGPT 每月 20 美元的 Plus 订阅用户开放。Dots 最初于 9 月推出，但此前仅面向起价 100 美元/月的 ChatGPT Pro 订阅用户，以及 Business Premium 和 Enterprise 用户。Dots 也将登陆欧洲经济区、英国和瑞士，同时 ChatGPT 移动应用将进行重新设计，方便用户更快捷地访问 Dots。Dots 是个人 AI 助理，被设计为可持续运行的智能体，用户可将任务直接交由其处理。",
    ),
    "Sachin Gupta Takes Groq’s Helm With A Plan To Scale AI Capacity": (
        "Sachin Gupta 执掌 Groq，计划扩张 AI 算力",
        "Groq 于 2026 年 12 月 2 日任命前 Google 云基础设施高管 Sachin Gupta 为首席执行官，由其负责一个 AI 云平台。他表示，该平台目前约有 54 兆瓦的在线容量，并将于 2027 年新增 NVIDIA 系统。",
    ),
    "OpenAI rolls out Dots agent to ChatGPT Plus": (
        "OpenAI 向 ChatGPT Plus 用户推出 Dots 智能体",
        "OpenAI 同时正在更新 ChatGPT 移动应用的设计，新增一个 Dots 标签页。",
    ),
    "AI Memory Needs Its Own Kilowatt-Hour": (
        "AI 记忆需要有自己的「千瓦时」计量单位",
        "问一位财务总监，一千瓦时电对公司的成本是多少，话还没说完答案就来了。问同一个问题：一个 token 的成本是多少？公司的 AI 助理记住了客户哪些信息、这些记忆每月花费多少？对话就会戛然而止。这不是财务总监的失职，而是我们整个行业的失职。我们出售生成式 AI 时，用的是方便卖方的计量单位：token、席位、积分。而 token 甚至都不是一个稳定的度量。",
    ),
    "Rangeview Raises $43M Series A to Expand Automated Foundry Capacity": (
        "Rangeview 完成 4300 万美元 A 轮融资，扩建自动化铸造产能",
        "Rangeview 于 2026 年 12 月 2 日宣布完成由红杉资本领投的 4300 万美元 A 轮融资，用于扩大其自动化金属铸造业务，完成位于埃尔塞贡多（El Segundo）铸造厂的建设，并启动第二座更大规模生产设施的筹建工作。",
    ),
    "Waabi Autonomous Trucks Deliver Cement for AI Data Center Construction": (
        "Waabi 自动驾驶卡车为 AI 数据中心建设运送水泥",
        "Crusoe 与 Waabi 于 2026 年 12 月 2 日宣布，由 Waabi Driver 驱动的自动驾驶卡车正在达拉斯与 Crusoe 在西德克萨斯州建设的 AI 数据中心站点之间执行常规商业水泥运输。该合作还涵盖支撑 Waabi 自动驾驶技术的物理 AI 系统的云计算服务。Detmar Logistics 是货运承运商，与 Waabi 合作完成前往 Crusoe 站点的全流程运输。",
    ),
    "OpenAI Expands Dots to ChatGPT Plus and Adds US Wallet Checkout": (
        "OpenAI 将 Dots 扩展至 ChatGPT Plus，并新增美国钱包支付",
        "OpenAI 于 2026 年 12 月 2 日宣布，其 Dots 已面向全球 ChatGPT Plus 订阅用户开放，并在商业套餐中提供更广泛的访问权限。此次扩展还让美国的 Plus 与 Pro 用户可通过 ChatGPT Wallet 批准由 Dots 辅助完成的购买，并同步带来更多访问渠道、新的安全评估和全新的隐私中心。",
    ),
    "Non-Consensual Deepfakes Proliferate, in Part, Because Discourse Is Stifled": (
        "非自愿深度伪造内容泛滥，部分原因在于相关讨论受到抑制",
        "深度伪造技术自诞生以来的八年里，其演变如今变得更难讨论或研究；一种维多利亚时代式的防火墙逐渐围绕这一话题筑起，原因在于：公开这类内容所在的领域，或指出这类内容在更知名的平台上也能获取，都可能传播并进一步助长被批评的做法本身。的确，开放公共访问的权利与……之间的张力，正是问题的核心。",
    ),
    "Micro:bit Foundation Releases Free AI Literacy Lessons for Schools": (
        "Micro:bit 基金会为学校发布免费 AI 素养课程",
        "这套免费课程单元向学生展示如何训练、测试并改进一个简单的机器学习模型；与此同时，英格兰正在就其课程大纲展开咨询。",
    ),
    "Nvidia’s Tim Teter Faces House Questions on AI Chip Export Controls": (
        "NVIDIA 总法律顾问 Tim Teter 就 AI 芯片出口管制接受众议院质询",
        "CNBC 于 2026 年 12 月 2 日报道，NVIDIA 总法律顾问 Tim Teter 已抵达国会山，参加一场闭门录音访谈，议员们正在审查先进 AI 芯片流向中国的情况，以及该公司对出口管制规定的遵守情况。此前，CEO 黄仁勋已于 2026 年 12 月 1 日接受闭门访谈，持续近 12 小时。官方媒体通告将 Teter 的出席时间定为上午 9:00。",
    ),
    "Fish Audio Launches Transcribe 2 for Voice Agents and Recordings": (
        "Fish Audio 发布 Transcribe 2，面向语音智能体与录音转写",
        "Fish Audio 于 2026 年 12 月 2 日宣布，Transcribe Stream 2 与 Transcribe 2 Pro 已在其 API 中上线，分别针对实时语音智能体与录制音频提供独立模型。发布优惠价为每会话小时 0.12 美元与每音频小时 0.06 美元，价格有效期至 2026 年 12 月 31 日。自 2027 年 1 月 1 日起，Stream 2 价格为每会话小时 0.26 美元，Pro 为每音频小时 0.16 美元。",
    ),
    "Empiric Earth’s BADAS 3 Tests What One Camera Can Do for Collision Avoidance": (
        "Empiric Earth 的 BADAS 3 测试单摄像头在避撞中的作用",
        "在离线测试中，这个拥有十亿参数的驾驶模型配合安全选择器，在 356 组配对场景中通过了 55 组；而采用默认排序时仅通过 17 组。",
    ),
    "Discovery Loop Raises $1.2B Seed to Automate Science and Engineering": (
        "Discovery Loop 完成 12 亿美元种子轮融资，用 AI 自动化科研与工程",
        "Discovery Loop 于 2026 年 12 月 2 日宣布完成超额认购的 12 亿美元种子轮融资，此时距离公司成立仅三个月。该公司致力于构建能够自动化机器学习、科学与工程研究的 AI 系统。本轮融资由 Radical Ventures 与 Khosla Ventures 联合领投，Lightspeed、Kleiner Perkins、Doerr Capital 和 Alphabet 亦参与投资。",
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
