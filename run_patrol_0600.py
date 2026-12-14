# -*- coding: utf-8 -*-
"""06:00 例行巡检：数据校验 + 翻译质量扫描 + 报告重建。"""
import json
import os
import re
import sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    news = load(NEWS)
    items = news["items"] if isinstance(news, dict) else news

    total = len(items)
    untranslated = [i for i in items if not i.get("translated")]
    empty_zh_title = [i for i in items if i.get("lang") == "en" and not i.get("title_zh")]
    empty_zh_summary = [i for i in items if i.get("lang") == "en" and not i.get("summary_zh")]
    ids = [i.get("id") for i in items]
    dup = [k for k, v in Counter(ids).items() if v > 1]

    date_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    time_re = re.compile(r"^\d{2}:\d{2}$")
    bad_date = [i for i in items if not date_re.match(i.get("date", ""))]
    bad_time = [i for i in items if not time_re.match(i.get("time", ""))]

    dates = sorted({i.get("date") for i in items})
    days = len(dates)

    print("=== 数据质量校验 ===")
    print(f"总条目: {total}")
    print(f"未翻译: {len(untranslated)}")
    print(f"空中文标题: {len(empty_zh_title)}")
    print(f"空中文摘要: {len(empty_zh_summary)}")
    print(f"重复ID: {len(dup)}")
    print(f"日期格式错误: {len(bad_date)}")
    print(f"时间格式错误: {len(bad_time)}")
    print(f"覆盖天数: {days}（{dates[0]} ~ {dates[-1]}）")
    print(f"翻译覆盖率: {(total-len(untranslated))/total*100:.2f}%")

    if empty_zh_summary:
        print("=== 空摘要条目（源站无摘要）===")
        for i in empty_zh_summary:
            print("  -", i.get("date"), i.get("source"), i.get("title", "")[:50])

    # 翻译质量启发式：中文标题里夹带明显的机翻硬伤关键词
    bad_markers = ["电池投资公司", "后勤额", "升级人类的", "迷性", "果公司", "人类公司"]
    suspicious = []
    for i in items:
        zh = i.get("title_zh", "") + " " + i.get("summary_zh", "")
        for m in bad_markers:
            if m in zh:
                suspicious.append((m, i.get("title", "")[:50]))
                break
    print(f"机翻硬伤标记命中: {len(suspicious)}")
    for m, t in suspicious[:10]:
        print(f"  - [{m}] {t}")

    ok = (not untranslated and not empty_zh_title and not dup
          and not bad_date and not bad_time and not suspicious)
    print("校验结果:", "ALL_OK" if ok else "NEEDS_ATTENTION")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
