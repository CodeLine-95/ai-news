# -*- coding: utf-8 -*-
"""2026-11-29 03:00 例行巡检：定稿 02:59 整点新增的 2 条 NLLB 硬伤。

本轮错译：
- Android Authority 被译成「安卓管理局」；Recompose 被译成「推」
- 「missed ... harmful actions」被译成「错过了 ... 有害行动」（应为「漏检」）
- 「prove anything / hold up in live deployments」被译成「证明了任何事物 / 保持强度」
同引擎重译会复现同类错误，沿用人工定稿覆盖表（优先级最高）。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")

FIXES = {
    "Samsung is testing a feature that changes the angle of photos you’ve already taken": (
        "三星正在测试一项可改变已拍摄照片拍摄角度的功能",
        "Android Authority 在 One UI 9.5 测试版的代码中发现了一项名为「Recompose（重构）」的功能，"
        "用户或许能在拍摄后改变照片的视角。这段代码属于三星的照片编辑器应用，建立在现有的「移动」（Move）工具之上。"
        "用户可在「移动」与「重构」之间切换，后者附带的文字说明写道：「用一根手指拖动即可改变视角。」"
        "「用两根手指可缩放、放大与旋转。」以及：「移动此滑块，让背景物体看起来更近或更远。」",
    ),
    "New study casts doubt on how AI companies test the safety systems meant to keep their agents in check": (
        "新研究质疑 AI 公司如何测试用于约束智能体的安全系统",
        "英国人工智能安全研究所（UK AI Security Institute）质疑：针对 AI 监控器的模拟破坏测试，是否真能说明问题。"
        "在一项新研究中，一款基于 GPT-5.4 构建的前 OpenAI 监控器，在标准攻击下仅漏过 0.2% 至 0.5% 的有害行为；"
        "但当研究人员采用优化后的方法时，漏检率接近 23%。该研究得出结论：仅靠模拟测试，"
        "无法证明监控器在真实部署中能站得住脚。",
    ),
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    titles, summaries = load(T_JSON), load(S_JSON)
    for key, (title_zh, summary_zh) in FIXES.items():
        titles[key] = title_zh
        summaries[key] = summary_zh
    save(T_JSON, titles)
    save(S_JSON, summaries)

    news = load(NEWS)
    fixed = 0
    for it in news["items"]:
        fix = FIXES.get(it.get("title"))
        if not fix:
            continue
        it["title_zh"], it["summary_zh"] = fix
        it["translated"] = True
        it["method"] = "manual"
        fixed += 1
    save(NEWS, news)
    print("定稿条目数:", fixed)


if __name__ == "__main__":
    main()
