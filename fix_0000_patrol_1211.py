# -*- coding: utf-8 -*-
"""2026-12-11 00:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

本轮 23:00~00:00 抓取新增 9 条英文资讯（均 method=nllb），逐条核对英文
原文后定稿。典型硬伤：Ai2→「艾 2」（应为 Ai2/艾伦人工智能研究所）、
Olmo→「奥尔莫」（模型名应保留 Olmo）、3,072 Cloud TPU v4 芯片数目错乱、
Anthropic→「人类」（公司名不可译）、Ascertain→「确定/阿斯克斯坦」（公司名）、
Sunflower→「太阳花」（公司名）、Sago→「萨戈」（调研机构名）等。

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
    "Ai2 Previews Next Olmo Model Trained on Google Cloud TPUs": {
        "title": "Ai2 预览下一代 Olmo 模型，基于 Google Cloud TPU 训练",
        "summary": "艾伦人工智能研究所（Ai2）发布了其下一代 Olmo 语言模型的早期技术预览，该模型与 Google Cloud 合作，在一组 3,072 颗 Cloud TPU v4 芯片上训练。2026 年 12 月 10 日的披露是一份进展报告，而非正式模型发布：后训练仍在进行中，Ai2 计划于 2027 年初推出完成版。该模型总参数量达 726 亿，在 17.8 天内用 14 万亿 token 完成预训练。",
    },
    "San Francisco Housing Fund Secures Up to $100M in OpenAI Loans": {
        "title": "旧金山住房基金获 OpenAI 至多 1 亿美元贷款承诺",
        "summary": "OpenAI 承诺提供至多 1 亿美元贷款，帮助停滞的旧金山住房项目动工，加入这场同样有 Anthropic 及慈善支持者参与的融资行动。2026 年 12 月 10 日的公告让这家 AI 公司在解决其所在地住房短缺问题上承担直接角色。该承诺支持旧金山住房催化剂基金，该基金由非营利组织住房加速器基金（HAF）在市政府支持下牵头。",
    },
    "AI Writes the Code. Who’s Securing It? Findings from the 2026 State of AI in AppSec Report": {
        "title": "AI 写代码，谁来保障安全？《2026 年 AppSec 中的 AI 现状报告》发现",
        "summary": "AI 编程助手与智能体现在产出了大量生产代码。对多数团队而言，这一转变的速度超过了配套安全流程的演进。Mend.io 一份基于调研的新报告量化了这一差距。《2026 年 AppSec 中的 AI 现状报告》调查了 500 名负责软件开发的安全从业者，均为经理级别及以上的全职员工；调研由 Sago 执行，回收时间为 2026 年 9 月 30 日至 10 月 4 日。核心结论：70% 的组织表示 AI 编写或大幅修改了至少四分之一的生产代码，32% 的组织这一比例达到一半或以上，77% 表示其开发者在使用 AI 助手或编程智能体。采用 AI 工具后，84% 的团队交付了更多代码，77% 也发现更多安全问题；83% 称修复问题更高效，但 50% 的待处理问题积压比一年前更大。",
    },
    "Ascertain Raises $24M in Equity to Expand Healthcare Administrative AI": {
        "title": "Ascertain 融资 2400 万美元股权，扩展医疗行政 AI 业务",
        "summary": "Ascertain 于 2026 年 12 月 10 日宣布已融资 2400 万美元，用于扩展一项在医疗机构现有系统中执行行政工作的服务。这笔资金将支持其在专科诊所中更广泛部署——执行任务的 AI 智能体与嵌入式人工专家协同工作，由后者监督运营并处理升级事项。",
    },
    "Supply Chain Dashboards Report Risk After It Happens. Prediction Has to Work Earlier": {
        "title": "供应链仪表板总是在风险发生后才告警，预测必须更早起作用",
        "summary": "多数供应链仪表板忠实反映过去：它们展示错失时间窗的货物、出现问题的供应商，以及停留时间翻倍的运输路线。等到某个模块变红，低成本的选择往往已经消失——重新预订更贵，加急更贵，上周本可调拨的库存已被别处占用。这一差距之所以重要，是因为严重的供应链中断已不再罕见。",
    },
    "Sunflower’s AI email app is designed to make your inbox a calmer place": {
        "title": "Sunflower 的 AI 邮件应用，旨在让你的收件箱更清爽平静",
        "summary": "凭借 420 万美元种子轮融资，Sunflower 用 AI 为收件箱提供个性化管理、减少杂乱，并帮助你以自己的语气回复邮件。",
    },
    "UK AISI Publishes Draft Best Practices for Frontier AI Oversight": {
        "title": "英国 AISI 发布前沿 AI 监督最佳实践草案",
        "summary": "英国人工智能安全研究所（AISI）发布了面向前沿 AI 开发者的首三份技术最佳实践草案，明确监测、报告与审批实践，强调培训、研究和内部部署，而非仅限公开发布。这三份自愿性文件日期为 2026 年 12 月 10 日，涵盖高风险内部监测、AI 研发自动化透明度与风险文档，均为供讨论的版本 1.0 文本，而非最终要求。草案秉持共同理念：开发者应作出足够精确、可被证伪的安全声明，并以独立专家可审视的证据为支撑，在安全与商业敏感性允许的范围内，将这些声明与证据分享给母国政府（开发者所在国）及公众。AISI 表示，选择这些领域是因为既有实践在其中最为薄弱，而其技术专长贡献最大。",
    },
    "Investing in San Francisco": {
        "title": "投资旧金山",
        "summary": "OpenAI 承诺向住房加速器基金提供至多 1 亿美元贷款，目标是帮助旧金山停滞的住房项目破土动工。",
    },
    "Meet the man who designed Anthropic’s wild corporate structure": {
        "title": "认识设计 Anthropic 奇特公司架构的人",
        "summary": "本期对话哈佛大学法学教授诺亚·费尔德曼（Noah Feldman），他协助设计了 Anthropic 极为不同寻常的公司架构：设有一个可任免董事会多数成员的长期利益信托（LTBT），七位创始人在一家有限责任公司中共同持有单一股份，另有一套失效保护机制，允许公司员工以多数票推翻整个体系。所有这些设计都是为了防止 Anthropic 的安全使命被逐利动机吞没。如今公司已上市，我们即将看到这套架构是否真能顶住压力。诺亚的履历对这类工作极具吸引力：他从宪法设计起步，曾为伊拉克和突尼斯宪法提供咨询。",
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
