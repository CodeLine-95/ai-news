# -*- coding: utf-8 -*-
"""1400 巡检：14:00 整点抓取新增 1 条（Simon Willison / LLM UI Smells），
NLLB 机翻标题与摘要硬伤明显，按原文人工定稿后回填覆盖表与数据文件。

用法：python3 scripts/fix_1400_patrol_1207.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EN_TITLE = "LLM UI Smells & How to Avoid Them"
ZH_TITLE = "LLM UI 设计的坏味道及如何避免"

ZH_SUMMARY = (
    "大家都熟悉大模型生成文本的那些「痕迹」——「worth naming」（值得命名）、"
    "「No X, no Y」、「that's why X mattered」（这就是 X 重要的原因）等等。"
    "你越是借助 Claude 这类工具来做 UI 设计，就越会注意到这些痕迹同样出现在界面设计里。"
    "Taylor Finley 在一份实用 Gist 里收集了不少这类例子。"
    "我在自己的实验里也遇到过很多：等宽字体的「眉题」与「战术感陈设」——"
    "Claude 喜欢在页面或区块顶部放上那种奇怪的全大写小标题；"
    "文案与标题里的「上下文泄漏」——模型总忍不住给任何工具加上"
    "「所有文件都在你的浏览器本地处理，无需上传到服务器」；"
    "还有「指甲盖」卡片与卡片套卡片——Claude 偏爱顶部带彩色弧线边框的卡片。"
)


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    t_path = os.path.join(BASE, "data", "titles_override.json")
    s_path = os.path.join(BASE, "data", "summaries_override.json")
    n_path = os.path.join(BASE, "data", "news.json")

    titles = load(t_path)
    summaries = load(s_path)
    titles[EN_TITLE] = ZH_TITLE
    summaries[EN_TITLE] = ZH_SUMMARY
    save(t_path, titles)
    save(s_path, summaries)

    data = load(n_path)
    items = data.get("items", [])
    n = 0
    for it in items:
        if (it.get("title") or "").strip() == EN_TITLE:
            it["title_zh"] = ZH_TITLE
            it["summary_zh"] = ZH_SUMMARY
            it["translated"] = True
            it["method"] = "manual"
            n += 1
    save(n_path, data)
    print("[fix] 人工定稿回填：覆盖表 1 处 / news.json %d 条" % n)
    return 0 if n else 1


if __name__ == "__main__":
    raise SystemExit(main())
