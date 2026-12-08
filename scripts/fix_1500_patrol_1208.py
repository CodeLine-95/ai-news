# -*- coding: utf-8 -*-
"""1500 巡检：15:00 整点抓取新增 1 条（Unite.AI / 预训练图像模型任意顺序编辑），
NLLB 机翻标题与摘要硬伤明显（「使用了 8 个小时的额外培训」等），
按原文人工定稿后回填覆盖表与数据文件。

用法：python3 scripts/fix_1500_patrol_1208.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EN_TITLE = "Researchers Unlock Image Editing in Pretrained AI Models With Eight Hours of Additional Training"
ZH_TITLE = "仅追加 8 小时训练，研究人员让预训练 AI 图像模型支持任意顺序编辑"

ZH_SUMMARY = (
    "训练一个 AI 图像生成器成本高昂；让现有模型以新方式运用已学到的知识，"
    "能让这笔投入发挥更大价值。Rishav Pramanik、Marco Pedersoli 与 Zhaozheng Yin "
    "在论文《解锁预训练自回归图像模型中的任意顺序生成》中提出一种适配方法："
    "只需约 8 小时额外训练，预训练图像生成器即可填补缺失区域、扩展图像边界，"
    "并重新生成指定区域。"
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
            it["method"] = "nllb+manual"
            n += 1
    save(n_path, data)
    print("[fix] 人工定稿回填：覆盖表 1 处 / news.json %d 条" % n)
    return 0 if n else 1


if __name__ == "__main__":
    raise SystemExit(main())
