# -*- coding: utf-8 -*-
"""2026-12-11 14:00 例行巡检：定稿 NLLB 机翻硬伤。

硬伤：
- The Verge 报道 Apple HomeView 更新，NLLB 把 "Apple now lets" 误译为「果现在允许」，
  "Apple says" 误译为「果说」（疑似 Apple 被截断为「苹/果」丢字），
  "tap into an app" 误译为「入应用程序」（缺「点进」）。
  按原文定稿：苹果（Apple）+ 点击进入应用。
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
MO_FILE = os.path.join(BASE, "manual_overrides.py")

FINAL = {
    "The HomeView’s first big update lets you chat with AI assistants like ChatGPT and Claude": {
        "title": "HomeView 首次重大更新：可与你像 ChatGPT 和 Claude 这样的 AI 助理聊天",
        "summary": "据 9to5Mac 报道，苹果（Apple）今日推出 HomeView 软件版本 27.3，这是这款新近发布的智能显示屏的首个重大软件更新。借助该更新，苹果现在允许 HomeView 用户与 ChatGPT、Gemini 和 Claude 等第三方 AI 聊天机器人对话。作为更新的一部分，苹果表示：「当连接到运行 iOS 27.3 或更高版本的 iPhone 时，受支持的第三方语音对话应用会自动出现在 HomeView 上。」你可以点进某个应用展开对话，但这些应用必须先安装在你的手机上才会显示在 HomeView 上。",
    },
}

def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]; changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_1400] %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(MO_FILE, "r", encoding="utf-8") as f:
        mo = f.read()
    t_part, rest = mo.split("SUMMARY_OVERRIDES", 1)
    add_t, add_s = [], []
    for en, vals in FINAL.items():
        needle = "'%s':" % en
        if needle not in t_part:
            add_t.append("    %r: %r," % (en, vals["title"]))
        if needle not in rest:
            add_s.append("    %r: %r," % (en, vals["summary"]))
    if add_t:
        idx = t_part.rstrip().rfind("\n}")
        t_part = t_part[:idx] + "\n" + "\n".join(add_t) + t_part[idx:]
    if add_s:
        idx = rest.rstrip().rfind("\n}")
        rest = rest[:idx] + "\n" + "\n".join(add_s) + rest[idx:]
    with open(MO_FILE, "w", encoding="utf-8") as f:
        f.write(t_part + "SUMMARY_OVERRIDES" + rest)
    print("[fix_1400] manual_overrides.py 标题+%d 摘要+%d" % (len(add_t), len(add_s)))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        d = json.load(f)
    n = 0
    for it in d["items"]:
        vals = FINAL.get(it.get("title", ""))
        if vals:
            it["title_zh"] = vals["title"]
            it["summary_zh"] = vals["summary"]
            it["method"] = "nllb+manual"
            n += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print("[fix_1400] news.json 回填 %d 条" % n)

if __name__ == "__main__":
    main()
