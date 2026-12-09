# -*- coding: utf-8 -*-
"""2026-12-10 07:00 巡检：整点抓取新入库条目机翻硬伤定稿。

硬伤类型：
1) 专名音译：Xage Security->谢奇安全公司、Globant->全球、X->埃克斯、
   Jensen/Jen-Hsun Huang->詹森黄/黄仁勋、Valkai 语义、Foil 未译。
2) 术语误译：resolved ticket->解决的工单（原「门票/票票」）、
   10-Q->10-Q 表（原「文件延迟 10-Q」）、RSUs->留任限制性股票单位。
3) 病句：NVIDIA 10-Q、Valkai「据了解…检查后」、Google AI Ultra 片段堆砌。

三层覆盖：news.json 回填 + JSON 覆盖表 + 代码层覆盖表（regen_overrides 再生）。
"""
import json
import os
import report

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
N_JSON = os.path.join(BASE, "data", "news.json")

FIXES = [
    ("2df136cfbf872943be6927c38af54e29",
     "以跨学科专长应对社会最重大的挑战",
     "自 2016 年招收首批学生以来，由数据、系统与社会研究所（IDSS）发起的麻省理工学院社会与工程系统（SES）博士项目，已形成一批致力于以跨学科专长应对社会最重大挑战的学生与校友群体。该项目目前有 52 名学生和 38 名校友。IDSS 主任、麻省理工学院政治学系福特国际社会科学教授 Fotini Christia 表示：「最重大的问题并非单纯属于工程学，也并非单纯属于社会科学。要真正解决这些问题，需要结合统计学、数据科学及其他学科。」"),
    ("417ee2cd32e6a701d0c5a06d009fa2f1",
     "AI 药物研发初创公司 Valkai 获红杉、Index、a16z 投资，估值达 15 亿美元",
     "由 29 岁的 Vignesh Rajendran 运营的初创公司 Valkai 于周三宣布完成 B 轮融资，这家成立近两年的公司估值达 15 亿美元。"),
    ("3f22a7347d89b8b50c4875fbdeec7bb2",
     "NVIDIA 提交延期的 10-Q 报告，财务报告内部控制仍被认定无效",
     "据美国证券交易委员会（SEC）备案记录，NVIDIA 截至 2026 年 10 月 25 日财季的 10-Q 季度报告延期提交，于 2026 年 12 月 9 日获受理，仍在公司申请的五个日历日延期期限内。在已完成的报告中，NVIDIA 首席执行官与首席财务官得出结论：由于财务报告内部控制存在重大缺陷，截至 10 月 25 日，披露控制与程序无效。"),
    ("69db9b8fa7a609e35a035d8ab8e4c97c",
     "Xage Security 融资 6500 万美元，用于保护关键基础设施与 AI 智能体",
     "零信任安全公司 Xage Security Inc. 提供基于身份识别的平台，用于保护关键基础设施与人工智能智能体。该公司今日宣布获得 6500 万美元新融资。"),
    ("1b0fb1c74eff1436a38ab66086fbd0b5",
     "X 前产品负责人创办信任基础设施初创公司 Foil",
     "随着智能体日益融入数字生活的各个环节，一家新初创公司试图帮助企业区分善意机器人与恶意机器人。"),
    ("2b63d57366f0d2c6fcb2c66b76d28453",
     "在支持的编码智能体中体验 Google AI Ultra 套餐",
     "一张简洁的说明横幅展示了 Gemini 图标与 Google AI Ultra，配文为「在支持的编码智能体中直接使用 Gemini 4」，并列出 Amp Code、Vercel 的 fx、Hermes Agent、omp、OpenClaw、OpenCode 和 Pi 等标签。"),
    ("c777290ca0e185a85491f33d92e4ce16",
     "Globant 推出按已解决工单计费的 AI 应用支持服务",
     "运行 SAP、Oracle JD Edwards 或 Salesforce 的企业，如今可以按经核实的工单解决量购买应用管理服务，而非按工时、席位或支持人员数量计费。Globant 于 2026 年 12 月 9 日通过其 Glob.AI 平台推出这三项服务，将受监督的 AI 智能体工作流扩展到核心企业系统的持续运营中。常规工单通过标准化的智能体工作流完成分流、诊断与解决。"),
    ("6c46f96f745f8f53ec02f01b26c99f30",
     "NVIDIA 警告投资者：黄仁勋丑闻或带来潜在财务影响",
     "在一份延期的财报文件中，该公司披露了有关政府调查的新细节，以及白宫在恢复黄仁勋首席执行官职务中所扮演的角色。"),
    ("4b9eeda51692bab0cce9c56828e3d2be",
     "NVIDIA 将首席执行官薪酬降至 1 美元，并向四名高管授予留任限制性股票",
     "在 11 月领导层变动之后，NVIDIA 将恢复职务的首席执行官黄仁勋（Jen-Hsun Huang）截至 2028 财年的年度基本工资降至 1 美元，同时向四名高级高管授予留任股权。Colette Kress 也因 2026 年 11 月代理首席执行官一职获得单独报酬。该薪酬方案于 2026 年 12 月 7 日经董事会薪酬委员会批准，NVIDIA 在 2026 年 12 月 9 日公开的一份证券备案文件中予以披露。"),
]


def main():
    titles = json.load(open(T_JSON, encoding="utf-8"))
    summaries = json.load(open(S_JSON, encoding="utf-8"))
    news = json.load(open(N_JSON, encoding="utf-8"))
    by_id = {it["id"]: it for it in news["items"]}

    ok = 0
    for iid, zh_t, zh_s in FIXES:
        it = by_id.get(iid)
        if not it:
            print("[WARN] id 未找到:", iid)
            continue
        en = (it.get("title") or "").strip()
        titles[en] = zh_t
        summaries[en] = zh_s
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["method"] = "manual"
        it["translated"] = True
        ok += 1
        print("[FIX]", iid[:8], "->", zh_t)

    json.dump(titles, open(T_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(summaries, open(S_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(news, open(N_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("[OK] 07:00 定稿 %d 条；覆盖表 标题=%d 摘要=%d；news.json=%d 条"
          % (ok, len(titles), len(summaries), len(news["items"])))

    report.main()
    print("[OK] 报告已重生成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
