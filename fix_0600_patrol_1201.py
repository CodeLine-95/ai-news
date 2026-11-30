# -*- coding: utf-8 -*-
"""2026-12-01 06:00 例行巡检：定稿 06:00 整点抓取新增的机翻硬伤。

问题包括：品牌误译（Anthropic→人类、Anthropic's call→人类的要求、
superintelligence→超级情报）、措辞硬伤（pace AI→加快人工智能、
minus the details→减去细节、beta→beta 未作术语统一）等。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，
并重新生成摘要报告，使报告与网站数据一致。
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
    "Dario Amodei outlines AI policy suggestions, Anthropic’s internal safety efforts": (
        "达里奥·阿莫迪概述 AI 政策建议与 Anthropic 内部安全工作",
        "Anthropic PBC 首席执行官达里奥·阿莫迪（Dario Amodei）今天发表了一系列建议，供政策制定者应对人工智能风险参考。他在一篇长文中概述了这些建议，也介绍了公司的内部安全工作。阿莫迪表示，Anthropic 已暂停开发下一个前沿模型，以应对潜在的安全风险。",
    ),
    "OpenAI echoes Anthropic’s call to pace AI, minus the details": (
        "OpenAI 呼应 Anthropic 放缓 AI 的呼吁，但未提供细节",
        "在 Anthropic 的达里奥·阿莫迪提出通过立法为 AI 发展设定节奏数小时后，OpenAI 的萨姆·奥特曼与格雷格·布罗克曼也呼吁对超级智能设定限制，但未说明政府应扮演的角色，也未给出任何执行机制。",
    ),
    "Anthropic Expands Claude Projects Beta to Team and Enterprise Plans": (
        "Anthropic 将 Claude Projects 测试版扩展至团队版与企业版套餐",
        "Anthropic 于 2026 年 11 月 30 日将重新设计的 Claude Projects 测试版扩展至团队版与企业版套餐。新版项目以一个名为「协调器」的主对话为中心，将请求与修改分派到研究、文档和代码等多个并行运行的独立线程中。此次更新让 Projects 不再只是把聊天、文件和指令归拢在一起的文件夹。",
    ),
    "At MIT, Darío Gil SM ’00, PhD ’03 says, “we are in the middle of a computing revolution”": (
        "MIT 的达里奥·吉尔（SM ’00、PhD ’03）：「我们正处于一场计算革命之中」",
        "美国能源部科学副部长、MIT 校友达里奥·吉尔（Darío Gil，SM ’00、PhD ’03）在 MIT.nano 主办的 2026 纳米峰会上表示：「我们正处于一场计算革命之中，它将改变美国乃至全球科学与工程实践。」在与 MIT 教务长 Anantha Chandrakasan 的对话中，吉尔讨论了「创世任务」（Genesis Mission）——一项利用人工智能在能源、发现科学与国家安全领域取得突破的全国性倡议。该任务已确定 33 项国家科技挑战，涵盖能源、物理科学、健康与太空等领域，并遴选 297 个项目加以应对，其中 15 个来自 MIT。吉尔说，这项事业有赖于合作。",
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

    print("[fix_0600_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
