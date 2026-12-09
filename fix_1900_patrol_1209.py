# -*- coding: utf-8 -*-
"""19:00 例行巡检：人工定稿晚间入库条目的 NLLB 机翻硬伤。

涉及 3 条 Unite.AI 晚间条目（发布时间 18:00~18:39）：
- Punctua Launches with Lightspeed-Led Funding to Deploy Claude
- ICEBERG 2.0 Improves Molecular Structure Ranking From Mass Spectra
- JIJZEPT Turns Business Rules Into Optimization Models Teams Can Deploy

NLLB 机翻出现专名音译崩坏（「冰 berg 2.0」「普朗图亚推出了 Lightspeed-Led 资金」）
与句式错乱（「改进了从质谱中分子结构排名」）。按既有巡检规范：
写覆盖表 JSON + 回填 data/news.json，再由 scripts/regen_overrides.py
固化到代码层 manual_overrides.py，保证线上发布后不被模型译文覆盖。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
DATA_FILE = os.path.join(BASE, "data", "news.json")

FIXES = [
    (
        "Punctua Launches with Lightspeed-Led Funding to Deploy Claude",
        "Punctua 完成 Lightspeed 领投融资，推进 Claude 部署",
        "据 Axios 2026 年 12 月 9 日报道，Punctua 完成一轮由 Lightspeed 领投、"
        "Anthropic 参与的融资。这家总部位于旧金山的初创公司将把工程团队派驻到大型企业"
        "内部，帮助把 Claude 集成到现有系统与工作流中，但交易条款未披露。公司在发布公告中"
        "称，其业务目标是推动企业 AI 从试点走向生产。",
    ),
    (
        "ICEBERG 2.0 Improves Molecular Structure Ranking From Mass Spectra",
        "ICEBERG 2.0 提升基于质谱的分子结构排序能力",
        "由 MIT 主导的研究团队推出 ICEBERG 2.0——一个深度学习模型，通过模拟分子在串联质谱中的"
        "碎裂方式，对未知分子的候选结构进行排序。据 MIT News 2026 年 12 月 9 日公告，其目标是"
        "在实测碎裂模式于参考库中找不到相近匹配时，把实验室验证聚焦于更小的候选集合。这篇经过"
        "同行评审、发表于《自然·方法》（Nature Methods）的论文报告：在 NIST'20 随机划分基准"
        "（M+H+ 加合物）上，ICEBERG 2.0 有 40.0% 的查询将正确结构排在第一位，而 ICEBERG 1.0 "
        "为 25.1%；对其中 92% 的查询，正确结构进入前十。在训练集与测试集结构互不相似的 "
        "MassSpecGym 上，该模型 top-1 准确率为 42%，top-10 为 81%。这些数字衡量的是从给定候选"
        "集中检索的能力，而非真实世界样本中可被确证识别的比例。",
    ),
    (
        "JIJZEPT Turns Business Rules Into Optimization Models Teams Can Deploy",
        "JIJZEPT 把业务规则转化为团队可部署的优化模型",
        "JIJ 的商业平台帮助团队把规划规则转化为数学模型、核验结果，并通过 API 加以运行。",
    ),
]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    for p in (T_JSON, S_JSON, DATA_FILE):
        if not os.path.exists(p):
            raise SystemExit("缺少文件: " + p)

    titles = load(T_JSON)
    summaries = load(S_JSON)
    data = load(DATA_FILE)
    items = data["items"] if isinstance(data, dict) else data

    # 备份
    for p in (T_JSON, S_JSON):
        shutil.copy2(p, p + ".bak.1900patrol1209")
    shutil.copy2(DATA_FILE, DATA_FILE + ".bak.1900patrol1209")

    patched = 0
    for en, zh_title, zh_summary in FIXES:
        titles[en] = zh_title
        summaries[en] = zh_summary
        for it in items:
            if it.get("title") == en:
                it["title_zh"] = zh_title
                it["summary_zh"] = zh_summary
                it["translated"] = True
                it["method"] = "manual_patrol_1900_1209"
                patched += 1

    save(T_JSON, titles)
    save(S_JSON, summaries)
    save(DATA_FILE, data)
    print("[fix1900] 回填条目 %d 条；标题覆盖 %d / 摘要覆盖 %d"
          % (patched, len(titles), len(summaries)))


if __name__ == "__main__":
    main()
