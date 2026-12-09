# -*- coding: utf-8 -*-
"""2026-12-10 01:00 例行巡检：定稿本轮新增 9 条的 NLLB 机翻硬伤。

主要问题：专名误译（Optimizely→优化、Mazda→马兹达、NIST→尼斯特、
Druva→德鲁瓦、Xage→谢奇、GI Partners→吉亚合作伙伴、Piva→皮瓦、
Academy Securities→学院证券）、标题截断（NIST 标题止于「的反」）、
病句（Chamath「正在博亚利桑那州将成为」、Mazda「模拟的崩」）等。
逐条定稿后写覆盖表（JSON + 代码层 manual_overrides）并回写 news.json。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
MO_FILE = os.path.join(BASE, "manual_overrides.py")

FINAL = {
    "Optimizely’s No-Code Variation Agent Runs On A Tuned Microsoft Model": {
        "title": "Optimizely 的无代码变体智能体运行于微调后的微软模型之上",
        "summary": "Optimizely 针对营销工作微调了一款微软 AI 模型，并将其部署到「变体开发智能体」中，让不具备编码经验的营销人员用日常语言描述页面改动，即可生成用于 A/B 实验或个性化活动的变体。在 2026 年 12 月 9 日公布的联合测试中，该公司称微调后的模型在其 Mark-Bench 基准上通过率达 68.4%，而 GPT-6.1 Sol 为 61.2%；据估算，其每任务成本略低于 0.05 美元，对比模型则为 0.65 美元。成本主张之所以重要，是因为一次网站更新、营销活动或实验可能触发大量模型调用，每一次都会增加 token 成本。Optimizely 称其智能体平台已突破 6 万亿 token 的运行速率，在这一规模下，单任务成本直接影响哪些营销工作流适合交由智能体运行。",
    },
    "OpenAI Reports Simulated Gains and Limits in Mazda Vehicle Design": {
        "title": "OpenAI 报告：马自达汽车设计中的模拟收益与局限",
        "summary": "马自达与 OpenAI 的合作打造出一个模拟溃缩吸能盒。OpenAI 于 2026 年 12 月 9 日报告称，该部件吸收的能量几乎是矩形起始部件的两倍，同时重量更轻、传递的峰值力相同。结果也暴露出孤立评估部件的局限：在马自达更高精度的整车仿真中，车头的一项空气动力学改进反而增大了整车总阻力。该吸能盒位于保险杠后方，通过溃缩来吸收碰撞能量。",
    },
    "NIST Seeks Feedback on Draft Super Intelligence Risk Framework": {
        "title": "NIST 就《超级智能风险管理框架》草案公开征求意见",
        "summary": "美国国家标准与技术研究院（NIST）自愿性 AI 风险指引的下一版本，将保留现有核心结构，同时针对智能体系统增加更明确的指引。NIST 于 2026 年 12 月 9 日发布《超级智能风险管理框架 2.0》初步公开草案，并开启为期 60 天的意见征集期，截止日期为 2027 年 2 月 8 日。作为 2023 年 1 月发布的《AI 风险管理框架 1.0》的继任者，该框架仍保持自愿、灵活的特点。",
    },
    "Billionaire investor Chamath Palihapitiya is betting Arizona will be the next AI data center hotspot": {
        "title": "亿万富翁投资者 Chamath Palihapitiya 押注亚利桑那州将成为下一个 AI 数据中心热点",
        "summary": "Chamath Palihapitiya 与 Anita Verma-Lallian 押注数亿美元，赌亚利桑那州将成为下一个 AI 基础设施枢纽——与此同时，电力紧张与社区反对正威胁着全美各地的数据中心建设。",
    },
    "David Gildea, VP of Product for AI at Druva – Interview Series": {
        "title": "Druva AI 产品副总裁 David Gildea 访谈",
        "summary": "David Gildea 是 Druva 的 AI 产品副总裁，领导 CTO 办公室的 Labs 团队。作为 CloudRanger 的创始人兼前 CEO（该公司于 2018 年被 Druva 收购），他在云自动化与数据基础设施领域拥有二十余年经验，致力于开发用于数据保护、调查与恢复的 AI 产品。Druva 提供云原生数据安全与韧性平台，覆盖云工作负载、SaaS 应用、数据中心及终端用户环境。",
    },
    "An AI sensor can tell from thin air when someone is taking an antidepressant": {
        "title": "AI 传感器无需样本、仅凭空气即可判断是否有人服用抗抑郁药",
        "summary": "每天服一片药听起来简单，但对抑郁症患者而言往往并非如此。疾病会消磨动力、扰乱记忆，让日常作息变得困难——包括那些本为帮助康复而设的作息。约一半重度抑郁症患者在服药六个月内便不再遵医嘱用药。有人苦于副作用，有人自觉好转而怀疑是否仍需治疗。过早停药会增加复发风险，而抑郁症严重复发可能带来致残症状甚至自杀念头。然而，识别漏服往往依赖患者自行记住并报告他们本就难以维持的作息。如今，麻省理工学院计算机科学与人工智能实验室（CSAIL）的研究人员开发出一款 AI 模型，有望填补这一空白。",
    },
    "C1.ai Earns FedRAMP Class C Certification for AI Agent Governance": {
        "title": "C1.ai 获得 FedRAMP C 级认证，可用于 AI 智能体治理",
        "summary": "继 Workday 旗下公司于 2026 年 12 月 9 日宣布通过 Knox Systems 获得联邦风险与授权管理计划（FedRAMP）C 级认证后，联邦机构如今可在授权的联邦云边界内，通过 C1.ai 的身份平台管理员工与 AI 智能体。该平台旨在为每一种身份提供限定范围的访问权限、执行策略、要求人工审批，并留存每一项操作的记录。",
    },
    "Xage Security Raises $65M Equity Financing to Expand AI Identity Security": {
        "title": "Xage Security 完成 6500 万美元股权融资，扩展 AI 身份安全业务",
        "summary": "Xage Security 宣布完成 6500 万美元股权融资，用于扩展其身份安全平台——该平台可统一管理 AI 智能体及其他人类与机器身份。公司于 2026 年 12 月 9 日宣布，本轮由 GI Partners 领投，使 Xage 累计融资额达 1.55 亿美元，助力其进一步进军企业 IT、云与 AI 环境。现有投资方 Piva Capital、SAIC 与 Aramco Ventures 参与了本轮，新投资方 Academy Securities 亦加入其中。",
    },
    "How Mazda and OpenAI are rethinking automotive design with Astra": {
        "title": "马自达与 OpenAI 如何借助 Astra 重新思考汽车设计",
        "summary": "马自达与 OpenAI 探索将 AI 智能体用于汽车设计，通过仿真测试碰撞部件、改进空气动力学，并为未来研究提供依据。",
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
        print("[fix_0100_1210] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    # 代码层覆盖表 manual_overrides.py（追加，避免线上持久卷不更新）
    with open(MO_FILE, "r", encoding="utf-8") as f:
        mo = f.read()
    add_t = []
    add_s = []
    for en, vals in FINAL.items():
        needle_t = "'%s':" % en
        needle_s = "'%s':" % en
        if needle_t not in mo.split("TITLE_OVERRIDES", 1)[-1].split("SUMMARY_OVERRIDES", 1)[0]:
            add_t.append("    %r: %r," % (en, vals["title"]))
        if needle_s not in mo.split("SUMMARY_OVERRIDES", 1)[-1]:
            add_s.append("    %r: %r," % (en, vals["summary"]))
    if add_t:
        mo = mo.replace("\n}\n\nSUMMARY_OVERRIDES", "\n" + "\n".join(add_t) + "\n}\n\nSUMMARY_OVERRIDES", 1)
    if add_s:
        # SUMMARY_OVERRIDES 是文件最后一个字典，在文件末尾的 } 前插入
        idx = mo.rfind("\n}")
        if idx != -1:
            mo = mo[:idx] + "\n" + "\n".join(add_s) + mo[idx:]
    with open(MO_FILE, "w", encoding="utf-8") as f:
        f.write(mo)
    print("[fix_0100_1210] manual_overrides.py 追加 title %d / summary %d" % (len(add_t), len(add_s)))

    # 回写 news.json
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    items = data["items"] if isinstance(data, dict) and "items" in data else data
    for it in items:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_0100_1210] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
