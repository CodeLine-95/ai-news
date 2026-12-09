# -*- coding: utf-8 -*-
"""18:00 例行巡检：人工定稿本轮新增的 SACR 报道机翻硬伤。

原文：Unclear ownership and superficial security checks leave companies
weeks behind AI-driven attackers, SACR finds（The Decoder, 17:49）。

NLLB 机翻把句式译崩（「使公司落后了几周，AI 驱动的攻击者」），
按既有巡检规范：写覆盖表 JSON + 回填 data/news.json，
再由 scripts/regen_overrides.py 固化到代码层 manual_overrides.py。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
DATA_FILE = os.path.join(BASE, "data", "news.json")

EN = "Unclear ownership and superficial security checks leave companies weeks behind AI-driven attackers, SACR finds"
ZH_TITLE = "SACR 研究：所有权归属不清、安全检查流于形式，令企业应对 AI 驱动攻击滞后数周"
ZH_SUMMARY = (
    "自主 AI 智能体已将漏洞发现变为寻常手段，但企业在修复上仍滞后数周。"
    "软件分析师网络研究机构（SACR）的分析指出，这一差距源于三方面："
    "漏洞归属责任不清、安全检查给用户带来虚假的安全感，以及安全市场碎片化。"
)

FIXES = [(EN, ZH_TITLE, ZH_SUMMARY)]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    for path in (T_JSON, S_JSON):
        shutil.copyfile(path, path + ".bak.1800patrol1209")

    titles = load(T_JSON)
    summaries = load(S_JSON)
    for en, zh_title, zh_summary in FIXES:
        titles[en] = zh_title
        summaries[en] = zh_summary
    save(T_JSON, titles)
    save(S_JSON, summaries)
    print("[fix_1800] 覆盖表已写入 %d 条定稿" % len(FIXES))

    data = load(DATA_FILE)
    hit = 0
    for it in data.get("items", []):
        if it.get("title") == EN:
            it["title_zh"] = ZH_TITLE
            it["summary_zh"] = ZH_SUMMARY
            it["translated"] = True
            it["method"] = "manual_patrol_1800_1209"
            hit += 1
    save(DATA_FILE, data)
    print("[fix_1800] data/news.json 回填 %d 条" % hit)
    if hit != len(FIXES):
        raise SystemExit("标题匹配数 %d 与定稿数 %d 不一致" % (hit, len(FIXES)))


if __name__ == "__main__":
    main()
