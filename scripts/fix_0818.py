"""08:18 例行巡检：定点人工定稿 1 条版本号条目。

sqlite-utils 4.4 标题为软件版本号，NLLB 直译仍等于原文，
被 translated 判定为「未翻译」并在每轮调度中反复重试。
按项目惯例（参见 datasette-charts 0.2a0）对该条标题+摘要人工定稿，
并沉淀到 titles_override.json / summaries_override.json，
再由 regen_overrides.py 同步到代码层 manual_overrides.py。

运行前请先停止 server.py，避免争写 data/news.json。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

import report
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_FILE = os.path.join(BASE, "data", "titles_override.json")
S_FILE = os.path.join(BASE, "data", "summaries_override.json")

EN_TITLE = "sqlite-utils 4.4"
ZH_TITLE = "sqlite-utils 4.4 发布：table.transform() 与 table.extract() 新增 before_swap 回调"
ZH_SUMMARY = (
    "sqlite-utils 4.4 发布：table.transform() 与 table.extract() 现支持 before_swap= 回调。"
    "借助该回调，你可以在数据行复制完成后、替换表取代原表之前检查或修改替换表（#1064）。"
    "该功能由 GPT-6.3 Astra 提出，用于解决 Datasette 列提取实现中的一个边界情况。"
)


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    data = load(DATA_FILE)
    titles = load(T_FILE)
    summaries = load(S_FILE)

    applied = 0
    for it in data.get("items", []):
        if (it.get("title") or "").strip() == EN_TITLE:
            it["title_zh"] = ZH_TITLE
            it["summary_zh"] = ZH_SUMMARY
            it["translated"] = True
            it["method"] = "manual"
            it.pop("needs_retranslate", None)
            it.pop("retranslate_attempts", None)
            applied += 1

    titles[EN_TITLE] = ZH_TITLE
    summaries[EN_TITLE] = ZH_SUMMARY

    dump(DATA_FILE, data)
    dump(T_FILE, titles)
    dump(S_FILE, summaries)

    print("[fix] 人工定稿 %d 条" % applied)
    print("[fix] 覆盖表 标题=%d 摘要=%d" % (len(titles), len(summaries)))
    report.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
