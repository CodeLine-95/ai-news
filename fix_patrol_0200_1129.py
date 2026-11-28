# -*- coding: utf-8 -*-
"""2026-11-29 02:00 例行巡检：定稿整点新增 3 条 NLLB 错译。

本轮错译：
- Apple 被译成单字「果」（应为「苹果」），标题与摘要均受影响
- 「文本输入、图像输出模型反复迭代」被译成「进行代的奇怪性」
- 「human advantage」被译成生硬的「人工智能人类优势」
同引擎重译会复现同类错误，沿用人工定稿覆盖表（优先级最高）。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")

FIXES = {
    "OpenAI’s new countersuit accuses Apple of ‘unlawfully pressuring vendors’": (
        "OpenAI 新反诉指控苹果「非法向供应商施压」",
        "今年夏天苹果起诉 OpenAI 后，OpenAI 提起反诉予以回击。",
    ),
    "Code-driven AI illustrations are more useful than images from dedicated image models": (
        "用代码驱动的 AI 插图比专用图像模型生成的图片更实用",
        "2026 年下半年发布的前沿大语言模型有一个有趣的趋势：相比前代，它们在视觉推理和创造性「设计」方面能力提升明显。"
        "如果你让这些文本输出模型绘制 2D 图像（或像前文讨论过的 3D 模型），很可能得到有用的结果，甚至颇具美感。"
        "最重要的是，由于这些图像由代码定义，你（或模型）可以进一步编辑，而不会出现与文本输入、图像输出模型反复迭代时那种难以把控的怪异之处。",
    ),
    "Predictions 2027 and beyond: Amazon’s Werner Vogels on the human advantage in AI": (
        "2027 年及以后的预测：Amazon 的 Werner Vogels 谈 AI 时代人类的优势",
        "人工智能的下一阶段，将以它把多少实用能力交到人们手中、以及组织能否长期负担、保障并掌控这些能力来衡量。"
        "模型智能只是这个等式的一部分，围绕它的架构将决定多少潜力能转化为实际的生产力。",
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
