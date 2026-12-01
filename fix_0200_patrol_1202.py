# -*- coding: utf-8 -*-
"""2026-12-02 02:00 例行巡检：定稿本轮新增 18 条 NLLB 机翻缺陷。

远端部署实例在 01:00 后自行抓取的 18 条资讯，本地后台调度本轮同步回来后
由 NLLB 翻译，出现品牌误译（Muse Charm→「穆斯魅力」、Waymo→「韦莫」、
Harness→「哈纳斯」、Orrön→「欧罗恩能源土地」、Incedo→「印塞多」、
Ergo 漏译等）、语义崩坏（「Google 添加了喜欢和人工智能搜索分析的出版商」、
「保护企业 exhaust→保护企业」）以及 1 条摘要空译。

沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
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
    "Google DeepMind launches lightweight CellGemma model to accelerate cancer treatment research": (
        "Google DeepMind 推出轻量级 CellGemma 模型，加速癌症治疗研究",
        "Google DeepMind 的人工智能研究人员将专长投入抗癌研究，推出名为 CellGemma 的新模型，"
        "旨在加速针对该疾病有前景的药物疗法研究。",
    ),
    "Incedo Brings Lighthouse and Navigator AI to AWS Marketplace": (
        "Incedo 将 Lighthouse 与 Navigator AI 引入 AWS 市场",
        "Incedo 正在推出面向特定行业的 Lighthouse 与 Navigator 产品，用于诊断业务变化并协调后续跟进工作。",
    ),
    "CellGemma: Predicting cell responses to help accelerate cancer research": (
        "CellGemma：预测细胞反应，助力加速癌症研究",
        "Google DeepMind 发布 CellGemma 开放基础模型，可预测人类细胞对药物、遗传改变、免疫信号及临床治疗的反应，"
        "帮助科研人员加速癌症研究。模型采用 Gemma 4 E4B 架构，拥有 45 亿有效参数。",
    ),
    "OpenAI Expands AWS Cybersecurity Access with Credits and Engineering": (
        "OpenAI 以额度与工程支持扩大 AWS 网络安全合作",
        "OpenAI 于 2026 年 12 月 1 日宣布扩大与 AWS 的合作：符合条件的客户可在 Amazon Bedrock 上使用 GPT-6 Cyber "
        "及其他 Daybreak 模型，并获得最高 2500 万美元由 OpenAI 出资的 AWS 额度。该方案还包括计划中的漏洞修复工作流，"
        "以及面向企业 AI 部署的联合工程支持。",
    ),
    "Nvidia teams up with AI labs and cybersecurity firms to build its next generation of open AI models": (
        "英伟达联合 AI 实验室与网络安全公司，打造下一代开放 AI 模型",
        "英伟达在 GTC 上发布 Nemotron 4 模型家族，专为长时间运行的编程与知识智能体设计。"
        "这些多模态模型据称可提供高达五倍的吞吐量，即便上下文窗口增长也能保持高效。首个变体 Nemotron 4 Super 计划于 2027 年初推出。",
    ),
    "US judge admonishes lawyer who ‘almost entirely depended’ on real-time AI use in court": (
        "美国法官训诫「几乎完全依赖」实时 AI 的律师",
        "即便法官当庭点名批评，这名律师在听证会剩余时间里仍继续使用 AI 回答问题。",
    ),
    "Google Adds Favorites and AI Search Analytics for Publishers": (
        "Google 为出版商新增「收藏」功能与 AI 搜索分析",
        "Google 于 2026 年 12 月 1 日宣布在搜索与发现中推出「收藏」功能，将搜索个人资料扩展至全球，"
        "并在 Search Console 中新增来自 AI 概览与 AI 模式的点击报告。该组合为出版商提供了培养回头读者的新方式，"
        "并可衡量 Google 的 AI 功能是否带来访问量。首批衡量指标变更上线即全球可用。",
    ),
    "Google DeepMind Releases CellGemma for Virtual Cancer Drug Screens": (
        "Google DeepMind 发布 CellGemma，用于虚拟癌症药物筛选",
        "Google DeepMind 于 2026 年 12 月 1 日发布 CellGemma，这是一个开放基础模型，"
        "可预测人类细胞对药物、遗传改变、免疫信号及临床治疗的反应。在实验室验证中，"
        "经该模型优先筛选的化合物使部分原本耐药的甲状腺癌细胞对 CAR-T 免疫疗法重新敏感。"
        "CellGemma 采用 Gemma 4 E4B 架构，拥有 45 亿有效参数。",
    ),
    "Harness Expands AWS Integrations for AI Agent Delivery and Governance": (
        "Harness 扩展 AWS 集成，支持 AI 智能体交付与治理",
        "Harness 于 2026 年 12 月 1 日宣布扩大与亚马逊云科技（AWS）的合作，面向企业立即提供相关集成，"
        "可将 AI 智能体交付至 Amazon Bedrock、执行支出上限，并保护 AWS 上的应用、API 与智能体。"
        "如今智能体能够编写代码、运行测试并部署到生产环境，企业也在 Bedrock 等服务上构建自己的智能体。",
    ),
    "Muse Charm launches this week, and it’s going on sale today": (
        "Muse Charm 本周发布，今日开售",
        "Meta 透露其 Muse Charm AI 设备售价 299 美元，现在向 Muse AI 智能体提问即可下单。"
        "据彭博社报道，该设备将于周四在 Meta 门店上架。Muse Charm 是一款带屏幕的小型设备，"
        "外形类似专注 AI 的电子宠物（Tamagotchi）。其理念是让用户通过它与 Muse AI 智能体对话，"
        "而不必掏出手机、在应用或浏览器中输入聊天内容，或使用智能眼镜。Muse Charm 兼容 iPhone 与 Android。",
    ),
    "Google DeepMind Adds Curation and Citation Checks to Antigravity": (
        "Google DeepMind 为 Antigravity 新增数据整理与引用核验",
        "Google DeepMind 于 2026 年 12 月 1 日推出 Dataset Curator 与 Citation Checker，"
        "为其智能体科学工作台 Antigravity 增加带来源链接的文献工具。此次更新还改进了 Paper Finder，"
        "可检索开放获取的论文、图表与补充文件。Dataset Curator 能将散落在 PDF、表格、图表和补充材料中的"
        "定量与定性发现转化为结构化数据集。",
    ),
    "Amazon Says Its Open-Weight Ergo AI Model Is the ‘Most Capable’ to Date": (
        "Amazon 称其开放权重模型 Ergo 是迄今「能力最强」的模型",
        "Ergo 为美国提供了本土的开放权重模型，以与中国及专有的 AI 实验室竞争。",
    ),
    "AWS adds open-weight AI model Ergo for agentic coding and complex workloads": (
        "AWS 新增开放权重 AI 模型 Ergo，面向智能体编程与复杂工作负载",
        "亚马逊云科技公司（AWS）今日推出 Amazon Ergo——一款大型开放权重人工智能模型，"
        "旨在自主执行复杂、长时间运行的任务，同时发布新硬件，该公司称其可大幅加速输出生成。",
    ),
    "AWS unveils Trainium3SR to bring faster inference and introduces advances across infra suite": (
        "AWS 发布 Trainium3SR 带来更快推理，并推出基础设施套件多项升级",
        "亚马逊云科技公司（AWS）今日在其定制芯片套件中推出一系列新进展，首当其冲的是 Trainium3SR——"
        "一套将 Trainium3 AI 训练芯片与新型基于 SRAM 的芯片相结合的新系统，使 AI 推理更快、更节能。",
    ),
    "Amazon releases its first open-weight model, Ergo, to protect enterprise ‘exhaust’": (
        "Amazon 发布首个开放权重模型 Ergo，防止企业数据外泄",
        "AWS 首个内部研发的开放权重 AI 模型定位为美国（而非中国）的模型，"
        "旨在防止企业与专有模型厂商共享其提示词和数据。",
    ),
    "Orrön Energy Lands 2.1 GW of Grid Offers for German Data Centers": (
        "Orrön Energy 为德国数据中心获得 2.1 GW 电网接入意向",
        "Orrön Energy 于 2026 年 12 月 1 日宣布，其德国数据中心项目获得总计 2.1 GW 的电网接入意向，"
        "另有 1.8 GW 用于电池项目。这些意向覆盖十个数据中心与电池项目，规模从 250 MW 到 780 MW 不等。"
        "多个项目地点靠近柏林等主要需求中心，所有项目的电网接入时间均在 2030 年之后。"
        "因此该公告涉及的是未来电力接入意向，而非 2.1 GW 的已运营数据中心容量。",
    ),
    "Waymo Chooses AMD Embedded Chips for Onboard Robotaxi Computing": (
        "Waymo 选用 AMD 嵌入式芯片用于自动驾驶出租车车载计算",
        "Waymo 与 AMD 于 2026 年 12 月 1 日宣布达成多年合作，Waymo 选用 AMD 的嵌入式计算技术"
        "（包括 x86 处理器），用于正扩展到更多车辆、乘客、城市与环境的自动驾驶平台。"
        "Waymo 工程副总裁 Satish Jeyachandran 表示：「车载计算是 Waymo Driver 不可或缺的组成部分。」",
    ),
    "MWM Secures $150M Financing Package to Accelerate App Acquisitions": (
        "MWM 获得 1.5 亿美元融资，加速应用收购",
        "AgilaCapital 于 2026 年 12 月 1 日宣布为 MWM 提供 1.5 亿美元融资方案，以加速应用收购，"
        "该交易使这家法国公司的创始人及管理团队重新获得多数股权。总部位于巴黎的独立技术投资机构 "
        "AgilaCapital 设立专项基金主导这笔少数股权投资，并召集其生态中的技术创业者参与交易。"
        "MWM 也组建起新的银行合作伙伴团队。",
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
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        pat = re.compile(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", re.M)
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

    import report
    report.main()

    print("[fix_0200_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
