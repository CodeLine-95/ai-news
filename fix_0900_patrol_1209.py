# -*- coding: utf-8 -*-
"""2026-12-09 09:00 例行巡检：人工定稿本轮新增的 2 条资讯。

NLLB 将公司名 Overland AI / Foil 直译为「过境 AI」「片」，并把
"equity round" 误译为「股权轮流」，逐条核对英文原文后定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Overland AI raises $360M to develop autonomous military vehicles": {
        "title": "Overland AI 融资 3.6 亿美元，研发自主军用车辆",
        "summary": "为美国军方研发自动驾驶车辆的初创公司 Overland AI Inc. 已筹集 3.6 亿美元资金，其中包括由 Benchmark 领投的 3 亿美元股权融资轮。Overland AI 今日表示，NEA、Sands Capital 及其他多家投资方也参与了本轮融资。",
    },
    "Foil Combines AI-Agent Detection With an Early-Access Browser": {
        "title": "Foil 将 AI 智能体检测与早期访问浏览器相结合",
        "summary": "Foil 以双线策略切入 AI 智能体安全：一方面提供软件，帮助企业识别并拦截滥用型自动化；另一方面推出浏览器，让可信智能体能够穿过机器人防御机制正常工作。Nikita Bier 于 2026 年 12 月 8 日宣布该公司成立，称他与 Alain Meier 共同创立，并将在 Meier 领导初创公司期间担任顾问。",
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
        print("[fix_0900_1209] 更新覆盖表:", os.path.basename(path), "改动", changed)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        vals = FINAL.get(it.get("title"))
        if not vals:
            continue
        it["title_zh"] = vals["title"]
        it["summary_zh"] = vals["summary"]
        it["translated"] = True
        it["method"] = "manual_patrol_0900_1209"
        hit += 1
        print("[fix_0900_1209] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_0900_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
