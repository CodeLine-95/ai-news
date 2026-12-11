"""2026-12-11 08:00 例行巡检修复脚本（确定性，不加载模型）。

1) 合并 data/*_fix_0800_1211.py 的人工定稿到 JSON 覆盖表；
2) 回填 data/news.json 中对应条目的译文；
3) 重生成 Markdown 摘要报告。
"""
import json
import os
import sys

import report
import translate

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
OVERRIDE_FILE = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OVERRIDE_FILE = os.path.join(BASE, "data", "summaries_override.json")

sys.path.insert(0, os.path.join(BASE, "data"))
from titles_fix_0800_1211 import TITLE_OVERRIDES          # noqa: E402
from summaries_fix_0800_1211 import SUMMARY_OVERRIDES      # noqa: E402


def _load(path, default):
    if not os.path.exists(path):
        return dict(default)
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception:
            return dict(default)


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    titles = _load(OVERRIDE_FILE, {})
    summaries = _load(SUMMARY_OVERRIDE_FILE, {})

    for k, v in TITLE_OVERRIDES.items():
        titles[k] = v
    for k, v in SUMMARY_OVERRIDES.items():
        summaries[k] = v

    with open(OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=1)
    with open(SUMMARY_OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=1)

    items = data.get("items", [])
    applied_t = applied_s = 0
    for it in items:
        en = (it.get("title") or "").strip()
        if titles.get(en):
            v = translate._fix_cjk_latin_spacing(titles[en])
            if it.get("title_zh") != v:
                it["title_zh"] = v
                it["translated"] = True
                applied_t += 1
        if summaries.get(it.get("summary") or ""):
            v = translate._fix_cjk_latin_spacing(summaries[it["summary"]])
            if it.get("summary_zh") != v:
                it["summary_zh"] = v
                it["translated"] = True
                applied_s += 1

    data["items"] = items
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    print("标题覆盖表 %d 条 / 摘要覆盖表 %d 条；回填标题 %d 处 / 摘要 %d 处"
          % (len(titles), len(summaries), applied_t, applied_s))
    report.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
