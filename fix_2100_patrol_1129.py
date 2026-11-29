# -*- coding: utf-8 -*-
"""21 点巡检：定稿 1 条 NLLB 机翻硬伤（本轮新增，The Decoder 20:37）。

'Anthropic rejects claims that Claude sabotages coding work tied to AI development'
译文把公司名 Anthropic 误译为「人类论坛」，且句尾多出句号、语序生硬。
人工定稿修正专有名词与措辞，并写回 JSON 覆盖表与 data/news.json。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = [
    (
        "Anthropic rejects claims that Claude sabotages coding work tied to AI development",
        "Anthropic 否认 Claude 破坏与 AI 开发相关编码工作的说法",
        "多名用户指责 Anthropic 的 Claude 故意破坏 AI 编码任务。一项覆盖 295 次测试会话的独立研究"
        "未发现相关证据，而且在提供 AI 上下文时 Claude 完成了更多工作。Anthropic 承认此前的隐藏"
        "保护措施是个错误，并将这种异常行为归因于模型过于谨慎。",
    ),
]


def main():
    for en, zh_title, zh_summary in FIXES:
        for path, val in ((T_JSON, zh_title), (S_JSON, zh_summary)):
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
            if d.get(en) != val:
                d[en] = val
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(d, f, ensure_ascii=False, indent=2)
                print("[fix_2100] 已更新覆盖表:", os.path.basename(path), "|", en[:50])

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        for en, zh_title, zh_summary in FIXES:
            if it.get("title") == en:
                it["title_zh"] = zh_title
                it["summary_zh"] = zh_summary
                it["translated"] = True
                it["method"] = "nllb+manual"
                hit += 1
                print("[fix_2100] 已回写:", en[:60])
    if hit:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("[fix_2100] 已回写 news.json，命中条目:", hit)
    else:
        print("[fix_2100] 未命中条目，未改动数据")


if __name__ == "__main__":
    main()
