# -*- coding: utf-8 -*-
"""2026-12-01 19:05 巡检：定稿发布后重启补抓的 3 条 NLLB 机翻硬伤。

问题包括：人名错乱（Hunter Schafer→"莎弗...亨特"、Michelle Yeoh→"米歇尔·耶奥"）、
术语错译（sunshine noir→"阳光黑色"、showrunner→"表演者"）、语句不通。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
"""
import json
import os
import re

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES_BY_ID = {
    "55f3925b497075d4e02c0092a17d6fa8": (
        "Hunter Schafer 与 Michelle Yeoh 成为科幻片新宠搭档",
        "在《银翼杀手 2099》（Blade Runner 2099）中，主演 Hunter Schafer 与 Michelle Yeoh 为一部科幻经典注入了全新活力。",
    ),
    "09ba8871ceae833240b24a5861ac2e37": (
        "《银翼杀手 2099》如何重塑科幻最具标志性的世界之一：幕后故事",
        "雷德利·斯科特（Ridley Scott）与丹尼斯·维伦纽瓦（Denis Villeneuve）拍出了两部视觉风格截然不同的电影。"
        "剧集主创 Silka Luisa 希望《银翼杀手 2099》呈现出一种“阳光黑色电影”（sunshine noir）的质感。秘诀是什么？不用 AI。",
    ),
    "7850220237ef411d9b74090a23288afd": (
        "NVIDIA 将工业 AI 拓展至全美工厂与供应链",
        "NVIDIA 于 2026 年 12 月 1 日宣布与软件和制造合作伙伴达成新的工业 AI 部署与制造项目，"
        "并公布了在美国生产价值最高达 5000 亿美元先进计算基础设施的计划。"
        "该公告涵盖工程软件、工厂规划与生产线检测，以及半导体制造、先进封装、光学组件、计算系统和模块化基础设施等领域。",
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

    title_map, summary_map, n = {}, {}, 0
    for it in data.get("items", []):
        iid = it.get("id")
        if iid in FIXES_BY_ID:
            zh_t, zh_s = FIXES_BY_ID[iid]
            en_t = it.get("title")
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            title_map[en_t] = zh_t
            summary_map[en_t] = zh_s
            n += 1

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, zh in title_map.items():
        put_override(T_JSON, en, zh)
    for en, zh in summary_map.items():
        put_override(S_JSON, en, zh)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES", title_map)
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES", summary_map)
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    print("定稿条数:", n)
    report.main()


if __name__ == "__main__":
    main()
