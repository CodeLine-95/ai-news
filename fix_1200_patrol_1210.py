# -*- coding: utf-8 -*-
"""2026-12-10 12:00 例行巡检：定稿本轮新增 2 条 NLLB 机翻硬伤。

1) SiliconANGLE「Magic 从前沿模型转向 AI 安全研究」：标题重复「转向」且
   末尾断句；摘要把 Anthropic PBC's Claude Code 误译为「人类 PBCsClaude Code」。
2) Unite.AI「AP 发现九个州失业网站离线」：把美联社（AP）误译为「美国通讯社」，
   「Attack Ties Were Unclear」误译为「攻击关系不清楚」；摘要语句不通顺。

定稿后同步三层：news.json + titles/summaries_override.json +
manual_overrides.py（由 scripts/regen_overrides.py 从 JSON 表重新生成）。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Startup Magic pivots from frontier model development to AI safety research after laying off a third of its staff": {
        "title": "裁员三分之一后，初创公司 Magic 从前沿模型研发转向 AI 安全研究",
        "summary": "人工智能初创公司 Magic AI Inc. 曾专注于训练专用编程模型，与 Cursor、Anthropic PBC 的 Claude Code 等产品竞争。在裁员约三分之一后，该公司宣布重大战略转向。",
    },
    "AP Found Nine State Unemployment Sites Offline; Attack Ties Were Unclear": {
        "title": "美联社发现九个州失业网站离线；是否与攻击有关尚不明确",
        "summary": "据美联社 2026 年 12 月 9 日报道，援引某个受影响州的政府官员消息，自 2026 年 12 月 4 日以来，至少 17 个州的失业系统遭到 AI 驱动的攻击，至少七个州关闭了在线门户。对于门户离线的州，申领者最直接的影响是无法在线访问，一些州指引民众在网站不可用期间改用电话服务。",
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
        print("[fix_1200] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    for it in data["items"]:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
            it["method"] = "manual"
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1200] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
