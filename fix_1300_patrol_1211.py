# -*- coding: utf-8 -*-
"""2026-12-11 13:00 例行巡检：补抓后定稿 NLLB 机翻硬伤。

硬伤：
- Micron（美光）被误译为「微型船舶」「迈克龙」，Ships 是动词「出货」而非名词「船舶」
- OpenAI 任命 CMO 标题语序崩坏
- Sakana AI AutoSim 摘要机翻腔（「平面视图」「染色扩展」「纸质搜索」「长时间推出」）
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
MO_FILE = os.path.join(BASE, "manual_overrides.py")

FINAL = {
    "Micron Ships Automotive LPDDR6 Samples for AI Vehicle Platforms": {
        "title": "美光出货面向 AI 汽车平台的车规级 LPDDR6 样本",
        "summary": "美光（Micron）已开始向部分生态合作伙伴出货车规级 LPDDR6 内存的合格样本，并在 2026 年 12 月 10 日的公告中称自己是首家出货此类内存的公司。这些样本让合作伙伴得以提前评估和验证面向未来汽车平台的内存；这是开发阶段的送样，并非已量产装车。",
    },
    "OpenAI Names Georgie Jeffreys CMO to Lead Global Marketing": {
        "title": "OpenAI 任命 Georgie Jeffreys 为首席营销官，统管全球营销",
        "summary": "OpenAI 已任命优步（Uber）营销负责人 Georgie Jeffreys 出任首席营销官，她将领导公司全球营销团队。联合创始人兼总裁 Greg Brockman 于 2026 年 12 月 10 日宣布这项任命；Jeffreys 将与首席企业事务官 Jill Hazelbaker 密切协作，后者的职责范围现涵盖营销与传播。",
    },
    "Sakana AI AutoSim Turns Physical Data Into Executable Simulation Code": {
        "title": "Sakana AI 推出 AutoSim：将物理数据转化为可执行模拟代码",
        "summary": "Sakana AI 发布了开源系统 AutoSim：编码智能体根据观测数据编写物理模拟器。AutoSim 返回的是可执行的模拟代码而非神经网络，方程、参数与假设均清晰可见。对构建科学模型的开发者而言，其产出是一个可运行、可审计、可编辑的模拟器。论文报告称，在 20 个物理数据集中的 9 个上取得了最低的末步误差。每个论文检索的预算为 30 次迭代，中位消耗约 9000 万供应商计量的 token；可在 CPU 上运行，8 核 CPU 上一次检索中位耗时约 10 小时，命令行工具需要 macOS 或 Linux、Node.js 22.13+ 及 Python 3.10–3.14。",
    },
    "Google’s newest speech transcription models are faster and make less mistakes": {
        "title": "Google 最新语音转录模型更快、错误更少",
        "summary": "Google 又推出了一批新的人工智能模型，这次聚焦语音转录这一重要任务。新模型名为 Gemini Transcribe Live 1 与 Gemini Transcribe 1，但尽管名称看似全新，它们实际上只是对 Google 现有转录模型的更新。",
    },
}

def main():
    # 1) JSON 覆盖表（标题 + 摘要）
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]; changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_1300] %s 改动 %d 条" % (os.path.basename(path), changed))

    # 2) 代码层 manual_overrides.py（线上持久卷不随发布更新，必须固化到代码）
    with open(MO_FILE, "r", encoding="utf-8") as f:
        mo = f.read()
    t_part, rest = mo.split("SUMMARY_OVERRIDES", 1)
    add_t, add_s = [], []
    for en, vals in FINAL.items():
        needle = "'%s':" % en
        if needle not in t_part:
            add_t.append("    %r: %r," % (en, vals["title"]))
        if needle not in rest:
            add_s.append("    %r: %r," % (en, vals["summary"]))
    if add_t:
        idx = t_part.rstrip().rfind("\n}")
        t_part = t_part[:idx] + "\n" + "\n".join(add_t) + t_part[idx:]
    if add_s:
        idx = rest.rstrip().rfind("\n}")
        rest = rest[:idx] + "\n" + "\n".join(add_s) + rest[idx:]
    with open(MO_FILE, "w", encoding="utf-8") as f:
        f.write(t_part + "SUMMARY_OVERRIDES" + rest)
    print("[fix_1300] manual_overrides.py 标题+%d 摘要+%d" % (len(add_t), len(add_s)))

    # 3) 直接回填 news.json
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        d = json.load(f)
    n = 0
    for it in d["items"]:
        vals = FINAL.get(it.get("title", ""))
        if vals:
            it["title_zh"] = vals["title"]
            it["summary_zh"] = vals["summary"]
            it["method"] = "nllb+manual"
            n += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print("[fix_1300] news.json 回填 %d 条" % n)

if __name__ == "__main__":
    main()
