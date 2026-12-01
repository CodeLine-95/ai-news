# -*- coding: utf-8 -*-
"""2026-12-02 06:00 例行巡检：定稿本轮新增 17 条 NLLB 机翻缺陷。

06:00 自动抓取新增 17 条；NLLB 出现专名误译（SpaceX→「太空公司」、
Nvidia→「诺维迪亚」、Anthropic→「人类」、Mistral→「米斯特拉」、
KERNEL→「基纳尔」、Sunrise Robotics→「太阳光机器人」等）与金额倒置
（$60M/$600M、$290M/$2.9B），另有个别摘要语义偏差。沿用既有策略：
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
    "A new form of memory helps robots learn complex skills": (
        "新型记忆机制帮助机器人学习复杂技能",
        "如果说「犯错是人类的本性」，那机器人堪称「超人」——它们比我们更容易出错，"
        "即便面对的是家务、工厂杂活这类我们觉得简单的任务。原因之一是机器人很难从过往经历中提取相关细节并实时行动，"
        "即便借助能同时理解视频、图像等视觉输入与自然语言的视觉语言模型（VLM）也是如此。"
        "近期的方案采用 AI 智能体——基于 VLM 的半自主程序，由它决定机器人何时该从漫长的摄像头画面历史中解读特定细节。"
        "但这可能导致错误、高昂的算力成本和反应迟钝。",
    ),
    "SpaceX is planning to launch $19 billion of chips into space every year": (
        "SpaceX 计划每年将价值 190 亿美元的芯片送入太空",
        "SpaceX 与 Nvidia 披露了埃隆·马斯克未来 Starmind 星座的芯片配置。",
    ),
    "KERNEL Raises $60M Series B at $600M Valuation to Build an AI Agent Runtime": (
        "KERNEL 以 6 亿美元估值完成 6000 万美元 B 轮融资，打造 AI 智能体运行时",
        "KERNEL 于 2026 年 12 月 1 日宣布完成由 Lightspeed Venture Partners 领投的 6000 万美元 B 轮融资，"
        "估值 6 亿美元，用于构建面向 AI 智能体的互联网运行时——将云浏览器与身份、登录和支付层结合起来。"
        "现有投资方 Accel 和 Y Combinator 继续参与，新投资方包括 Refract.vc 和 Relational Capital。",
    ),
    "GED & Me Data Links AI Tutor Use to Higher Math Retake Pass Rates": (
        "GED & Me 数据：使用 AI 导师与数学重考通过率提升相关",
        "GED 测试服务于 2026 年 12 月 1 日发布新数据：在其 GED & Me 应用中使用 AI 导师备考数学重考的成人学习者，"
        "通过率为 43%，而未使用者为 29%。对比还涵盖持续性：在此前未通过的学习者中，"
        "AI 导师用户有 53.8% 回来继续学习，未使用者为 39%。",
    ),
    "Nvidia previews new Nemotron reasoning, decision models": (
        "Nvidia 预览新款 Nemotron 推理与决策模型",
        "Nvidia 计划开源一组面向知识工作和成本敏感任务优化的人工智能模型。"
        "这家芯片巨头今天在华盛顿特区的 GTC 活动上预览了这些算法。Nvidia 新的旗舰开源模型家族名为 Nemotron 4。",
    ),
    "Once worth over $1B, bankrupt Character.AI is poised to sell user data for $10M to an anonymous bidder": (
        "曾估值超 10 亿美元、现已破产的 Character.AI 拟以 1000 万美元向匿名买家出售用户数据",
        "42 个州的检察长正试图阻止 Character.AI 的数据出售交易，理由是买家不必遵守该聊天机器人的隐私政策。",
    ),
    "Sunrise Robotics Secures $40M Series A for European Expansion": (
        "Sunrise Robotics 获得 4000 万美元 A 轮融资，用于欧洲扩张",
        "Atomico 于 2026 年 12 月 1 日宣布领投 Sunrise Robotics 的 4000 万美元 A 轮融资。"
        "这家总部位于卢布尔雅那的公司正在为工厂开发自主、AI 驱动的双臂单元。"
        "资金将用于扩大现有客户现场的部署、拓展更多市场，并在欧洲扩充工程、部署与商务团队。"
        "现有投资方 Plural、Seedcamp 和 Tapestry 跟投。",
    ),
    "Mistral releases its first open multimodal embedding model and it rivals systems six times its size": (
        "Mistral 发布首个开放多模态嵌入模型，性能可媲美规模六倍于它的系统",
        "Mistral Multimodal Embed（内部代号 Clipstral）是这家法国 AI 公司推出的新型开放嵌入模型，"
        "可将图像、视频和文本映射到共享向量空间。",
    ),
    "Reported Google Roadmap Outlines Personal AI Agent for Search": (
        "据报道，Google 路线图勾勒搜索的「个人 AI 智能体」形态",
        "据 The Verge 2026 年 12 月 1 日转述，Business Insider 报道称看到 Google 面向 2027 年及更远的内部路线图，"
        "其中提出「个人知识智能体」版搜索：基于用户兴趣为其执行操作。该路线图的组织框架分为学习、建议与行动三部分，"
        "将传统搜索与聊天机器人及 AI 智能体能力融合。",
    ),
    "Anthropic seemed poised to end privacy — then its research dropped": (
        "Anthropic 似乎即将终结隐私——随后其研究出炉",
        "连日来，AI 圈谣言四起——不是关于所谓中国间谍或大规模 IPO，而是我们所熟知的互联网加密将走向终结。"
        "知名评论者担心 Anthropic 内部的一个 AI 模型已破解 2048 位 RSA——这一加密标准对互联网平台、金融基础设施和加密货币至关重要。"
        "然而随着新研究发布，Anthropic 表示目前支撑互联网的加密标准仍然安全；"
        "相反，内部 AI 模型发现后量子计算防御体系中存在一处缺口，而科学家原本认为这一体系极其坚固。",
    ),
    "At GTC DC, Nvidia takes aim at AI’s bottlenecks beyond the chip": (
        "在 GTC DC 上，Nvidia 瞄准芯片之外的人工智能瓶颈",
        "本周 Nvidia 来到华盛顿参加 GTC DC。对一家靠芯片崛起的公司而言，这次的主题颇有些不同："
        "GTC DC 强调，如今阻碍人工智能发展的已不再是芯片本身。",
    ),
    "Google reportedly plans to ‘fundamentally shift’ Search with AI": (
        "据报道，Google 计划用 AI「根本性改变」搜索",
        "据 Business Insider 报道，Google 计划把搜索转变为「个人知识智能体」——了解你的兴趣并能代表你采取行动。"
        "在一份勾勒 2027 年及以后计划的内部路线图中，Google 搜索负责人 Liz Reid 据称表示，"
        "她希望「从根本上改变人们对 Google 搜索的看法，因为它现在可以帮助你处理更私人化的生活问题」。"
        "该文件称，Google 力求通过把搜索引擎与聊天机器人和 AI 智能体能力结合，在「学习、建议与行动」三方面做得更好。",
    ),
    "Altera Seeks FPGA Safety Certification Through NVIDIA Halos Lab": (
        "Altera 寻求通过 NVIDIA Halos 实验室获得 FPGA 安全认证",
        "Altera 于 2026 年 12 月 1 日宣布加入 NVIDIA Halos AI 系统检查实验室，"
        "评估其基于 FPGA 的设计如何整合 NVIDIA 安全技术，并推进面向物理 AI 系统的认证。"
        "当前测试将 NVIDIA Holoscan Sensor Bridge 与 Altera Agilex 5 FPGA 系统结合，以加速高速传感器融合。"
        "后续工作还包括面向机器人技术的工业边缘 AI 平台 NVIDIA IGX Thor。",
    ),
    "SpaceX Seeks Air Permit for 4.3 GW of Bloom Energy Fuel Cells at Starmind": (
        "SpaceX 为 Starmind 的 4.3 GW Bloom Energy 燃料电池申请空气许可",
        "据 TechCrunch 2026 年 12 月 1 日转述彭博社报道，SpaceX 正为其位于得克萨斯州博卡奇卡的 Starmind AI 数据中心"
        "申请安装 4.3 吉瓦 Bloom Energy 燃料电池的许可。审查的关键在于监管机构是否将该安装与邻近的涡轮机项目分开评估。"
        "路透社报道称，SpaceX 已于 2026 年 11 月 13 日向得克萨斯州环境质量委员会提交空气质量许可申请。",
    ),
    "TerraFirma Raises $290M Series B at $2.9B Valuation to Expand Robotic Fleet": (
        "TerraFirma 以 29 亿美元估值完成 2.9 亿美元 B 轮融资，扩充机器人机队",
        "TerraFirma 于 2026 年 12 月 1 日宣布完成由 Felicis 领投的 2.9 亿美元 B 轮融资，估值 29 亿美元。"
        "这家总部位于奥斯汀的建筑公司把 AI 驱动的规划软件、改装重型机械与远程机器人操作员结合起来，在活跃工地开展土方工程。"
        "资金将用于扩充机器人机队、增加设备类型，并支持更大规模的公共与私人项目。Kleiner Perkins、Bain Capital Ventures 等投资方参与本轮。",
    ),
    "AWS Plans to Deploy 2 Million More NVIDIA GPUs for AI Compute": (
        "AWS 计划再部署 200 万块 NVIDIA GPU 用于 AI 算力",
        "AWS 于 2026 年 12 月 1 日宣布，计划在 2027 年至 2028 年期间额外部署 200 万块 NVIDIA GPU，"
        "并称现有部署已是全球规模最大的 NVIDIA GPU 集群。这项在 re:Invent 上公布的扩张，"
        "与客户训练模型、大规模推理带来的加速计算需求增长直接相关。Amazon 在芯片公告中称，"
        "其制造速度已超过每周 5 万个服务器机架，相当于约每 14 秒就产出一块 AI 芯片。",
    ),
    "Amazon Pairs Trainium3 with SRAM Chip to Accelerate AI Inference": (
        "Amazon 将 Trainium3 与 SRAM 芯片配对，加速 AI 推理",
        "Amazon 于 2026 年 12 月 1 日推出 Trainium3SR——把 Trainium3 与专用静态随机存取存储器（SRAM）芯片配对以加速 AI 推理的系统。"
        "公司称，Ergo 在这套组合硬件上每秒可达到 2200 个输出 token，而仅在 Trainium3 上则超过 400 个。"
        "Trainium3SR 目前限量预览，未来几个月将增加产能。",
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

    print("[fix_0600_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
