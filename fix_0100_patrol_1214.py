# -*- coding: utf-8 -*-
"""2026-12-14 01:00 例行巡检：定稿本轮新增 2 条资讯的 NLLB 机翻硬伤。

本轮 00:00 整点抓取新增 2 条英文资讯（method=nllb），逐条核对英文原文后定稿。
硬伤：Bienenelfe→「Benenelfe」(专名拼错)、「染色扩展」(chrome 误译为染色)、
「本地语文」(context 误译)、「GUF」(GGUF 漏字母)、「AI 维京坡」(viking slop 误译)。
定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Aleph Alpha Releases Bienenelfe-Mini: 11.9B MoE, 0.65B Active Params": {
        "title": "Aleph Alpha 发布 Bienenelfe-Mini：119 亿参数 MoE，激活参数 6.5 亿",
        "summary": (
            "Aleph Alpha 发布了 Bienenelfe-Mini——一个开放权重的英德双语小型混合专家（MoE）模型。"
            "它总参数量为 119 亿，但每个 token 仅激活 6.5 亿参数，采用 Apache 2.0 许可证。"
            "核心规格：原生上下文 262,144 token（外推可达约 100 万）；单 GPU 即可运行，"
            "FP8 权重约 12.2 GB（H100、B200），BF16 约 23.8 GB（单张 A100），"
            "笔记本与 CPU 可用 GGUF Q4_K_M 约 8 GB；在 Aleph Alpha 自测套件上综合得分 65.5，"
            "领先 Qwen3.5 4B（59.4），落后 Inkling 2 Mini（77.5），其中 AIME 2026（英文）"
            "最高达 86.9，Humanity's Last Exam Diamond（英文）最低为 5.4。"
            "Bienenelfe-Mini 是 Aleph Alpha Bienenelfe 系列中最小的成员，"
            "专为英语与德语设计的稀疏 MoE 语言模型。"
        ),
    },
    "There’s more to the AI viking slop that’s circulating the internet": {
        "title": "网上流传的「AI 维京垃圾内容」远不止表面那么简单",
        "summary": (
            "这些视频呼应了在极右翼政治运动周围挥之不去的维京风格意象。"
        ),
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
