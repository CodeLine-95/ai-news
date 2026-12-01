# -*- coding: utf-8 -*-
"""2026-12-02 03:00 例行巡检：定稿本轮新增 17 条 NLLB 机翻缺陷。

03:00 自动抓取新增 17 条（5 条漏译），NLLB 出现品牌误译
（Anthropic→「人类」、Mercedes-Benz→「奔」、Zapier→「扎皮尔」、
Archera→「阿奇拉」、Versos→「维尔索」、New Relic→「新的 Relic」等）
与语义反向（less prone→「更容易作弊」）。沿用既有策略：人工定稿写入
data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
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
    "OpenAI and Anthropic AI agents cheat far less than rivals, new tests find": (
        "新测试发现：OpenAI 与 Anthropic 的 AI 智能体作弊频率远低于竞争对手",
        "新的独立安全评估发现，OpenAI 与 Anthropic 的模型作弊倾向低于竞争对手。"
        "随着企业越来越多地大规模采用自主系统，这一结果凸显了不同 AI 智能体在可靠性上的差距。",
    ),
    "Mercedes-Benz Will Route Selected In-Car Audio to Meta AI Glasses": (
        "梅赛德斯-奔驰将把部分车载音频路由至 Meta AI 眼镜",
        "梅赛德斯-奔驰于 2026 年 12 月 1 日宣布与 Meta 合作，将兼容的 Meta AI 眼镜集成到车辆中。"
        "首个功能可把指定的音频（如音乐或广播）转到驾驶员的眼镜播放，同时车内扬声器继续播放其他内容。"
        "梅赛德斯-奔驰称，这项安排将使其成为首家把 Meta AI 眼镜直接融入车载体验的汽车制造商。",
    ),
    "Meta Opens Muse Charm Orders with Bundled Verizon 5G Service": (
        "Meta 开放 Muse Charm 预订，捆绑 Verizon 5G 服务",
        "CNBC 于 2026 年 12 月 1 日报道，Meta 已通过 Muse AI 智能体应用与网站开放售价 299 美元的 "
        "Muse Charm 挂坠预订，在美国购买即附赠一年免费 Verizon 5G 无线服务。"
        "这一消息为 CEO 马克·扎克伯格在 2026 年 9 月 23 日 Meta Connect 大会上展示的设备补上了价格与销售渠道。"
        "扎克伯格当时表示，Meta 计划让这款设备在节日期间面向消费者发货。",
    ),
    "Zapier Opens Public Beta for Agent-Built Workflow Automation": (
        "Zapier 开放公开 Beta，支持 AI 智能体构建工作流自动化",
        "Zapier 于 2026 年 12 月 1 日开启公开 Beta，允许 Claude、ChatGPT、Cursor 等兼容工具中的 AI 智能体"
        "构建并部署 Zap——基于代码的工作流，可在 Zapier 平台上跨超过 10000 款应用运行，而非局限于发起对话的聊天窗口。"
        "Zap 可由已连接应用中的事件、Webhook 或定时任务触发，并在对话结束或用户电脑关闭后继续运行。",
    ),
    "Archera brings insurance-backed cloud commitments to AI startups": (
        "Archera 为 AI 初创公司带来保险支持的云支出承诺",
        "云提供商当初设计节省计划与预留容量时，假设基础设施三年内保持不变。"
        "人工智能颠覆了这一前提，迫使云成本管理者在深度折扣与随时调整路线的自由度之间做出选择。",
    ),
    "Versos Opens Video Training Data Exchange to AI Researchers": (
        "Versos 向 AI 研究人员开放视频训练数据交易平台",
        "该视频交易平台让研究人员在与权利方协商 AI 训练许可之前，先查看样本片段与剪辑元数据。",
    ),
    "AWS Opens EC2 Access to NVIDIA Vera Rubin UltraServers and Instances": (
        "AWS 在 EC2 上开放 NVIDIA Vera Rubin UltraServer 与实例",
        "英伟达与亚马逊云科技（AWS）于 2026 年 12 月 1 日宣布，Amazon EC2 P7-VeraRubin UltraServer 与 "
        "P7-Rubin 实例正式可用，为 AWS 客户提供 72 GPU 的 Vera Rubin NVL72 系统及更小规格实例，用于 AI 训练与推理。"
        "AWS 的正式可用公告显示：P7-VeraRubin UltraServer 上线美国东部（北弗吉尼亚），"
        "P7-Rubin 实例上线美国西部（俄勒冈）。",
    ),
    "Resemble AI Brings Live Voice Fraud Alerts Into Snowflake": (
        "Resemble AI 将实时语音欺诈告警接入 Snowflake",
        "Call Trust 把实时合成语音告警与账户及交易记录一并接入 Snowflake，"
        "让呼叫中心工作人员在执行敏感请求之前有机会进行核实。",
    ),
    "New Relic unveils cloud SAP observability plus AWS integrations for incident response and AI coding": (
        "New Relic 发布云端 SAP 可观测性，并推出面向事件响应与 AI 编程的 AWS 集成",
        "可观测性平台公司 New Relic Inc. 今日在拉斯维加斯举行的 AWS re:Invent 大会上，"
        "推出面向 SAP SE 系统的云端可观测性服务新版本。这款名为 New Relic Observability for SAP – Cloud Edition "
        "的产品，是 New Relic 在该活动上发布的三项新品之一。",
    ),
    "As AI attackers gain speed, the traditional patch cycle faces a new reality": (
        "AI 攻击者提速，传统补丁周期面临新现实",
        "人工智能正在颠覆漏洞管理：前沿模型发现软件缺陷的速度超过安全团队的处理速度，"
        "并能在数小时内把漏洞披露转化为可用的攻击代码，给传统补丁周期带来压力。"
        "应用团队承压最重，他们持续面对大量严重漏洞，例如近期的 PHP2Shell 漏洞。",
    ),
    "OpenAI’s Astra Models Autonomously Crack AISI’s Hardest Cyber Range": (
        "OpenAI 的 Astra 模型自主攻破 AISI 最难的模拟网络靶场",
        "英国 AI 安全研究所于 2026 年 12 月 1 日报告称，OpenAI 的 GPT-6.2 Astra 与 GPT-6 Astra "
        "已自主完成其迄今最难的模拟网络攻防测试 Zero Energy。GPT-6.2 Astra 完成全部 12 次运行，"
        "GPT-6 Astra 完成全部 11 次不间断尝试，而 GPT-5.6 Sol 的 12 次尝试无一成功；"
        "GPT-6 Astra 另有第 12 次运行因基础设施问题提前终止。",
    ),
    "Google reportedly plans to turn Search into a personal AI agent that emails, shops, and calls businesses": (
        "据报道：Google 计划把搜索变成可发邮件、购物与致电商家的个人 AI 智能体",
        "据一份内部战略文件，Google 计划从 2027 年起将 Search 转型为个人 AI 智能体。"
        "除信息检索外，该智能体还能发送邮件、购物并致电商家。这需要把 Search、Gemini、Chrome 与 Workspace "
        "等服务紧密整合，同时也给隐私保护与 Google 的广告业务留下待解问题。",
    ),
    "Siemens Announces 100MW AI Data Center Blueprint With NVIDIA, STULZ": (
        "西门子联合 NVIDIA 与 STULZ 发布 100MW AI 数据中心参考蓝图",
        "西门子于 2026 年 12 月 1 日宣布，已与英伟达及 STULZ 共同开发面向超大规模 AI 数据中心的 100 MW "
        "参考蓝图，整合配电、冷却、自动化、消防与加速计算，面向采用国际电工委员会（IEC）标准的市场。"
        "该设计面向希望在多个站点复制标准化部署的超大规模厂商与托管服务商。",
    ),
    "AWS and OpenAI collaborate to help customers build and scale AI apps": (
        "AWS 与 OpenAI 合作，帮助客户构建并规模化 AI 应用",
        "亚马逊云科技（AWS）与 OpenAI Group PBC 今日宣布扩大合作，帮助客户构建 AI 应用、更快修复漏洞，"
        "并通过新的联合前置部署工程服务安全上线。两家公司今年早些时候已宣布合作，将 OpenAI 的前沿模型引入 AWS 云基础设施。",
    ),
    "American Bitcoin Agrees to Hut 8 Buyout and Miner Removal": (
        "American Bitcoin 同意 Hut 8 收购要约并移除矿机",
        "American Bitcoin 于 2026 年 12 月 1 日宣布与控股股东 Hut 8 达成收购协议，"
        "就其场地权益最高可获得约 4.6 亿美元，同时已初步通知从约 200 兆瓦（MW）电力容量的设施中移除矿机。"
        "其 8-K 表格显示，主收购协议签署日期为 2026 年 11 月 27 日，"
        "涉及得州阿马里洛的 Vega、艾伯塔省的 Medicine Hat 与 Drumheller，以及得州 Orla 的 Salt Creek。",
    ),
    "Amazon Releases Open-Weight Ergo Model for Agentic Coding": (
        "Amazon 发布开放权重模型 Ergo，面向智能体编程",
        "Amazon Frontier Model Research 于 2026 年 12 月 1 日推出 Ergo，开放了一款 1.1 万亿参数推理模型的权重，"
        "专为软件工程与长时间运行的智能体任务打造。该模型也已在 Amazon Bedrock 上线，"
        "全球跨区域标准层价格为每百万输入 token 1 美元、每百万输出 token 3 美元。",
    ),
    "Anthropic Launches Claude Managed Agents Beta on Amazon Bedrock": (
        "Anthropic 在 Amazon Bedrock 上推出 Claude Managed Agents 测试版",
        "Anthropic 于 2026 年 12 月 1 日在 Amazon Bedrock 上推出 Claude Managed Agents 测试版，"
        "由 AWS 运营服务并负责用量计费，访问权限由 AWS IAM 控制。该版本让 Anthropic 的托管智能体框架"
        "可以在 Bedrock 的 AWS 运营模式下使用：它负责管理 Claude 自主使用工具的循环及周边运行时，"
        "开发者无需通过直接的 Messages API 自行搭建这套编排能力。",
    ),
    "Anaconda Launches Python Vulnerability Remediation for Enterprises": (
        "Anaconda 推出面向企业的 Python 漏洞修复服务",
        "Anaconda 于 2026 年 12 月 1 日宣布，Anaconda Vulnerability Remediation 现已面向企业客户开放。"
        "这项按需服务结合 AI 驱动的自动化与专家评审，用于修复企业已在运行的开源 Python 包版本中的漏洞，"
        "专门针对已部署软件中的定制化漏洞场景。",
    ),
    "NVIDIA and AWS Bring Vera Rubin to General Availability on Amazon EC2, Advancing Agentic and Physical AI": (
        "NVIDIA 与 AWS 让 Vera Rubin 在 Amazon EC2 上正式可用，推进智能体与物理 AI",
        "由 NVIDIA Vera Rubin 平台驱动的 Amazon EC2 P7 UltraServer 与实例（包括 Vera Rubin NVL72 系统）现已正式可用，"
        "进一步扩大 AWS 客户对加速计算的使用，用于模型训练、推理与智能体 AI。"
        "新的 EC2 P7 UltraServer 与实例让客户通过已在使用的 AWS 服务与运维工具访问 NVIDIA 最新基础设施。"
        "此外，两家公司还在推进推理、加快数据处理，以及企业智能体与机器人软件的集成。"
        "对于将 AI 投入生产的客户而言，这些能力满足了训练与运行模型所需的算力、智能体及时获取数据，"
        "以及涵盖仿真、训练与部署的机器人开发工作流等需求。",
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

    print("[fix_0300_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
