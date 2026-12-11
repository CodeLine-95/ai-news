# -*- coding: utf-8 -*-
"""2026-12-11 10:00 例行巡检：定稿本轮新增 1 条的 NLLB 机翻硬伤。

问题：SiliconANGLE 的 Runlayer 融资条目把 "Microsoft bigwigs" 误译为
「Microsoft 的大公司的」，摘要「科技行业一些最大的名字」亦不通顺。
逐条定稿后写三层覆盖表（JSON + news.json + 代码层 manual_overrides.py），
并重新生成 Markdown 摘要报告。
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
MO_FILE = os.path.join(BASE, "manual_overrides.py")

FINAL = {
    "Agentic security startup Runlayer gets $90M in funding from Iconiq, Khosla and Microsoft bigwigs": {
        "title": "智能体安全初创公司 Runlayer 获 Iconiq、Khosla 与微软等科技巨头 9000 万美元投资",
        "summary": "人工智能安全初创公司 Runlayer 今日宣布完成 9000 万美元融资，投资方包括科技行业多家重量级机构。",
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
        print("[fix_1000_1211] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    # 代码层覆盖表 manual_overrides.py（追加，避免线上持久卷不更新）
    with open(MO_FILE, "r", encoding="utf-8") as f:
        mo = f.read()
    add_t, add_s = [], []
    for en, vals in FINAL.items():
        needle = "'%s':" % en
        if needle not in mo.split("TITLE_OVERRIDES", 1)[-1].split("SUMMARY_OVERRIDES", 1)[0]:
            add_t.append("    %r: %r," % (en, vals["title"]))
        if needle not in mo.split("SUMMARY_OVERRIDES", 1)[-1]:
            add_s.append("    %r: %r," % (en, vals["summary"]))
    if add_t:
        mo = mo.replace("\n}\n\nSUMMARY_OVERRIDES", "\n" + "\n".join(add_t) + "\n}\n\nSUMMARY_OVERRIDES", 1)
    if add_s:
        idx = mo.rfind("\n}")
        if idx != -1:
            mo = mo[:idx] + "\n" + "\n".join(add_s) + mo[idx:]
    with open(MO_FILE, "w", encoding="utf-8") as f:
        f.write(mo)
    print("[fix_1000_1211] manual_overrides.py 追加 title %d / summary %d" % (len(add_t), len(add_s)))

    # 回写 news.json
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data["items"] if isinstance(data, dict) and "items" in data else data
    changed = 0
    for it in items:
        en = it.get("title", "")
        if en in FINAL:
            it["title_zh"] = FINAL[en]["title"]
            it["summary_zh"] = FINAL[en]["summary"]
            it["method"] = "nllb+manual"
            changed += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1000_1211] news.json 回写 %d 条" % changed)

    # 重新生成摘要报告
    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix_1000_1211] 报告已重生成")


if __name__ == "__main__":
    main()
