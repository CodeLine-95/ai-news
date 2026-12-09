# -*- coding: utf-8 -*-
"""10:00 巡检：10:05 整点轮新增 1 条人工定稿。

机翻硬伤：DOJ→司法部（应补「美国」）、links...to→「链接到」（应为
「关联至/与……相关联」）、Nvidia→Nvidia（应统一「英伟达」）。
按英文原文重写标题与摘要，写入覆盖表并回填 news.json。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

T = {
    "DOJ links Megaspeed to multibillion-dollar Nvidia-chip smuggling scheme":
        "美国司法部将 Megaspeed 与数十亿美元英伟达芯片走私案相关联",
}

S = {
    "DOJ links Megaspeed to multibillion-dollar Nvidia-chip smuggling scheme":
        "美国司法部今日解封一份替代起诉书，指控三名男子涉嫌参与一项数十亿美元的计划，"
        "非法将装载英伟达（Nvidia Corp.）人工智能芯片的计算机服务器转移至中国。",
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    tj = os.path.join(BASE, "data", "titles_override.json")
    sj = os.path.join(BASE, "data", "summaries_override.json")
    nj = os.path.join(BASE, "data", "news.json")

    titles = load(tj)
    summaries = load(sj)
    titles.update(T)
    summaries.update(S)
    dump(tj, titles)
    dump(sj, summaries)

    data = load(nj)
    fixed = 0
    for it in data["items"]:
        key = it.get("title")
        if key in T:
            it["title_zh"] = T[key]
            it["summary_zh"] = S[key]
            it["translated"] = True
            it["method"] = "manual_patrol_1000_1209"
            fixed += 1
    dump(nj, data)
    print("[fix1000] 定稿 %d 条；覆盖表 标题%d / 摘要%d"
          % (fixed, len(titles), len(summaries)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
