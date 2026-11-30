# -*- coding: utf-8 -*-
"""15:00 例行巡检：定稿 6 条 NLLB 译文硬伤。

本轮 15:00 整点抓取新增 2 条（Unite.AI / InfoQ AI），并复查了近两日
译文，发现 6 条机翻硬伤：语序错乱（CT 生物标志物条目）、产品名误译
（Microsoft Foundry -> 「Microsoft 工厂」、Synapse PACS 被吞掉）、公司名
误译（Circles -> 「圈子」）、术语误译（robotic welding payload -> 「机器人
接用品」）、标题生硬（MIT 框架条目）。脚本回写三处，确保部署端持久卷与
代码层覆盖表一致、不被后续重译流程回退：
  1) data/news.json
  2) data/titles_override.json / data/summaries_override.json
  3) manual_overrides.py（代码层）
并重新生成摘要报告。
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

FIXES = {
    "AI Model Predicts CT Biomarkers and Disease Risk From 3D Body Shape": (
        "AI 模型仅凭 3D 体形即可预测 CT 生物标志物与疾病风险",
        "北美放射学会（RSNA）于 2026 年 11 月 30 日公布一项研究：一种神经网络无需人口统计信息，仅凭外部 3D 体形就能预测由 CT 得出的身体成分生物标志物与疾病概率。研究摘要涵盖 48,392 次扫描，包括开发阶段测试与独立外部验证。",
    ),
    "Microsoft Foundry Adds an Optimization Loop for Production Agents": (
        "Microsoft Foundry 为生产环境智能体加入优化闭环",
        "微软为 Microsoft Foundry 加入持续改进能力：把生产环境的追踪记录、专家标注与评估结果接入智能体优化器，由优化器提出并对智能体指令、技能与模型方面的改动进行排序。「洞察」功能已正式可用，优化器与训练选项仍处于预览阶段。",
    ),
    "MIT Framework Maps When AI Assistance Helps or Hurts Human Decisions": (
        "MIT 框架厘清 AI 辅助何时有益、何时损害人类决策",
        "据 MIT News 2026 年 11 月 30 日报道，麻省理工学院研究人员构建了一个框架，用于判断 AI 辅助在何时可能改善或损害人类决策。在针对选择题答案的实证分析中，AI 辅助把正确率从无人协助时的 61.2% 提升至 82.4%；不过 GPT-4o 单独作答的得分高于其与人类搭档协作的得分。论文《相关性忽视与信任下的 AI 辅助分类》（AI-Assisted Classification under Correlation Neglect and Trust）指出，仅看模型准确率无法预测人机团队的表现。",
    ),
    "Circles Sets Global Growth Plan Around AI-Native Telecom Platform": (
        "Circles 围绕 AI 原生电信平台制定全球增长计划",
        "Circles 于 2026 年 11 月 29 日宣布其 AI 原生电信运营平台 Circles X 的国际增长计划。该平台旨在把 AI 与自动化嵌入客户及业务流程；公司同时公布了超过 5 亿美元的平台已签约合同总额，以及 StarHub 选用该平台的消息。需注意，这一数字是已签约合同价值，并非已确认收入或已收到现金。",
    ),
    "Lockheed Martin Sends Robotic Welding Payload to Space Station": (
        "洛克希德·马丁将机器人焊接载荷送往国际空间站",
        "洛克希德·马丁于 2026 年 11 月 29 日宣布，其 JOINS 机器人焊接载荷已启程前往国际空间站，将在暴露的太空环境中测试机器人金属连接技术。该项目获得美国宇航局 910 万美元资助以及公司追加投资；JOINS（在轨连接演示）硬件于上午 10:47 发射升空。",
    ),
    "Fujifilm to Embed RADPAIR’s Agentic Reporting in Synapse PACS": (
        "富士胶片将把 RADPAIR 的智能体报告功能嵌入 Synapse PACS",
        "RADPAIR 于 2026 年 11 月 29 日宣布与富士胶片医疗美洲公司（FUJIFILM Healthcare Americas Corporation）合作，将其 Genesis 智能体 AI 报告平台嵌入 Synapse Enterprise PACS。该工作流让放射科医生无需离开阅片工作区，即可查看影像并创建、编辑和定稿报告。富士胶片计划在北美放射学会年会 RSNA 2026 上演示这一嵌入式工作流，作为即将发布的 Synapse PACS 7.6 版的一部分。RADPAIR 产品页将 Genesis 标为 RSNA 2026 测试版，并称试用版即将推出，因此本次公告涉及的是即将发布与演示，而非正式全面上线。",
    ),
}


def update_code_overrides():
    """在 manual_overrides.py 的两个字典末尾插入条目（幂等）。"""
    path = os.path.join(BASE, "manual_overrides.py")
    src = open(path, encoding="utf-8").read()
    inserted = 0
    for dict_name, idx in (("TITLE_OVERRIDES", 0), ("SUMMARY_OVERRIDES", 1)):
        start = src.find(dict_name + " = {")
        if start < 0:
            print("[warn] 未找到", dict_name)
            continue
        end = src.find("\n}", start)
        if end < 0:
            print("[warn] 未找到", dict_name, "闭合")
            continue
        for en, (title_zh, summary_zh) in FIXES.items():
            if en in src[start:end]:
                continue
            value = (title_zh, summary_zh)[idx]
            src = src[:end] + "\n    %r: %r," % (en, value) + src[end:]
            inserted += 1
    if inserted:
        open(path, "w", encoding="utf-8").write(src)
    print("[fix] 代码层覆盖表新增 %d 条" % inserted)


def main():
    fp = os.path.join(DATA, "news.json")
    with open(fp, encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"] if isinstance(db, dict) else db

    tov = json.load(open(os.path.join(DATA, "titles_override.json"), encoding="utf-8"))
    sov = json.load(open(os.path.join(DATA, "summaries_override.json"), encoding="utf-8"))

    changed = 0
    for en, (title_zh, summary_zh) in FIXES.items():
        matched = False
        for it in items:
            if it.get("title", "") != en:
                continue
            matched = True
            for key, value in (("title_zh", title_zh), ("summary_zh", summary_zh)):
                if it.get(key) != value:
                    it[key] = value
                    it["translated"] = True
                    it["method"] = "nllb+manual"
                    changed += 1
                    print("[fix] %s: %s" % (key, en))
        if not matched:
            print("[warn] 未匹配到条目", en)
        tov[en] = title_zh
        sov[en] = summary_zh

    json.dump(tov, open(os.path.join(DATA, "titles_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(sov, open(os.path.join(DATA, "summaries_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(db, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    update_code_overrides()
    print("[fix] 变更 %d 处" % changed)

    r = subprocess.run([sys.executable, os.path.join(BASE, "report.py")],
                       cwd=BASE, capture_output=True, text=True)
    print("[report] rc=%d %s" % (r.returncode, (r.stdout or r.stderr)[-300:]))


if __name__ == "__main__":
    main()
