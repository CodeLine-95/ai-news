# -*- coding: utf-8 -*-
"""2026-12-02 20:00 例行巡检：定稿本轮新增 4 条 NLLB 机翻缺陷。

问题：专名误译（Cognizant→"认知人员"）、术语误译（Local AI→"局部人工智能"、
for sport→"为运动"、Refreshing Stale→"清爽的稳定"）、语义崩坏。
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
    "Will Congress hunt Jensen Huang for sport?": (
        "美国国会会追究黄仁勋吗？",
        "在我看来，硅谷决定借黄仁勋来兜售公司价值的「伟人史观」，在战略上相当愚蠢——"
        "不过至少能给我们提供点娱乐。自黄仁勋穿着悔罪的棉衣荣耀回归英伟达以来，我们学到了什么？"
        "他有足够的空闲时间，每天做一个半小时的心理治疗。据报道，他「向董事会披露了除已广泛报道的两起之外的其他私情，"
        "但对自己的行为表示悔过」。（请注意：私情，是复数。）",
    ),
    "Cognizant Buys Illumifin to Bring Agentic AI to Insurance Operations": (
        "Cognizant 收购 Illumifin，将智能体 AI 引入保险运营",
        "Cognizant 于 2026 年 12 月 2 日宣布，已完成对 illumifin 的收购。"
        "这家保险科技与第三方管理服务商约有 2900 名员工（主要在美国和印度）将加入 Cognizant。"
        "公司计划把智能体 AI 与自动化应用于大量保单和理赔工作流。交易财务条款未披露。"
        "Cognizant 称 illumifin 是美国领先的保险科技与第三方管理服务商。",
    ),
    "AI Has So Many Problems. Local AI Might Solve Them All": (
        "AI 问题成堆，本地 AI 或许能一一化解",
        "厌倦了担心黑客攻击、隐私泄露，以及困扰现代 AI 的一切问题？"
        "那就把模型跑在本地——彻底摆脱企业控制。",
    ),
    "Presentation: Refreshing Stale Code Intelligence": (
        "演讲：刷新陈旧的代码知识",
        "Jeff Smith 探讨了智能体代码生成中的「智能鸿沟」，解释了为什么 RAG 无法检索那些未被记录的"
        "「部落知识」。他分享了关于 PR 评审疲劳、代码仓库指纹识别的具体数据，以及工程负责人如何在"
        "有限的上下文预算下提取架构约束、排定优先级，并在整个软件开发生命周期中执行持久的代码库规则。",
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

    print("[fix_2000_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
