"""2026-12-12 09:00 例行巡检修复脚本（确定性，不加载模型）。

合并本轮人工定稿到三层覆盖表（data JSON + manual_overrides.py 代码层），
对全部英文条目跑确定性重清洗，回填人工译文并重生成摘要报告。
当前抓取周期已结束（下一轮 10:00），可安全写 data/news.json。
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
from titles_fix_0900_1212 import TITLE_OVERRIDES      # noqa: E402
from summaries_fix_0900_1212 import SUMMARY_OVERRIDES  # noqa: E402


def _load(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception:
                pass
    return dict(default)


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    titles = _load(OVERRIDE_FILE, {})
    summaries = _load(SUMMARY_OVERRIDE_FILE, {})

    new_t = sum(1 for k in TITLE_OVERRIDES if k not in titles)
    new_s = sum(1 for k in SUMMARY_OVERRIDES if k not in summaries)
    titles.update(TITLE_OVERRIDES)
    summaries.update(SUMMARY_OVERRIDES)

    with open(OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=1)
    with open(SUMMARY_OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=1)

    items = data.get("items", [])
    cleaned = applied_t = applied_s = 0
    for it in items:
        en = (it.get("title") or "").strip()
        if not en:
            continue
        if it.get("lang") == "en":
            for field in ("title_zh", "summary_zh"):
                zh = it.get(field) or ""
                src = it.get("title") if field == "title_zh" else it.get("summary")
                if zh:
                    new_zh = translate._restore_terms(translate._clean_zh(zh), src or "")
                    new_zh = translate._fix_cjk_latin_spacing(new_zh)
                    if new_zh != zh:
                        it[field] = new_zh
                        cleaned += 1
        if titles.get(en):
            v = translate._fix_cjk_latin_spacing(titles[en])
            if it.get("title_zh") != v:
                it["title_zh"] = v
                it["translated"] = True
                it["method"] = "manual"
                applied_t += 1
        if summaries.get(en):
            v = translate._fix_cjk_latin_spacing(summaries[en])
            if it.get("summary_zh") != v:
                it["summary_zh"] = v
                it["translated"] = True
                applied_s += 1

    data["items"] = items
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    print("[fix_0900_1212] 覆盖表合并：标题 +%d（共 %d），摘要 +%d（共 %d）"
          % (new_t, len(titles), new_s, len(summaries)), flush=True)
    print("[fix_0900_1212] 确定性重清洗 %d 条，人工标题 %d 条，人工摘要 %d 条"
          % (cleaned, applied_t, applied_s), flush=True)

    report.main()
    print("[fix_0900_1212] 报告已重生成", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
