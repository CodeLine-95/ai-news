# -*- coding: utf-8 -*-
"""2026-12-12 04:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

04:00 整点抓取新增 6 条英文资讯（method=nllb），逐条核对英文原文后定稿。
典型硬伤：Midjourney→「中途旅行」、Oura→「乌拉/欧拉」、Astra→「阿斯特拉」、
video frames→「视频框架」、feeding on itself→「自我养」、AI explosion→「人工智能爆炸」
以及 3 条摘要截断/语序崩坏。
定稿后写三层：JSON 覆盖表 + news.json + 代码层 manual_overrides.py（由
scripts/regen_overrides.py 从 JSON 表再生成），保证线上与本地一致、重启后
不被模型译文覆盖。键用英文原标题（从 news.json 读取，避免特殊字符手抄错误）。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

# 按 id 定稿（id 稳定，避免特殊字符标题手抄误差）
BY_ID = {
    "e7dc9db8a9dd96bcdfbc0216c406b871": {
        "title": "Oura 完成对 Counsel Health 的收购，将 AI 指导与医生相连",
        "summary": "Oura 于 2026 年 12 月 11 日宣布完成对 Counsel Health 的收购，这家可穿戴设备制造商由此获得一家初级保健公司的所有权，该公司的服务将医疗 AI 与持证医生相结合。Oura 应用现有的集成已允许会员先从 AI 辅助指导入手，并在需要时加入经过委员会认证的医生；因此本次交割改变的是这条护理路径的所有权，而非新引入该服务。",
    },
    "041adb55434aecb57c8491634b1f81ce": {
        "title": "推出 GPT‑6.3 Astra",
        "summary": "我们正式推出 GPT‑6.3 Astra，这是面向你最棘手工作的全新旗舰模型。",
    },
    "cb6f5cba8658c36e643cf2cca087c2b9": {
        "title": "OpenAI 称 GPT-6.3 Astra 现在可原生理解视频与音频",
        "summary": "OpenAI 正在推出 GPT-6.3 Astra，这是其全新、更高效的旗舰 AI 模型，据该公司称，它首次能够原生感知音频与视频。此前需要先用工具把动作与声音拆解为静态图像和文本转录，现在 GPT-6.3 Astra 可以直接处理这些信息。其结果是创意任务性能大幅提升——它能察觉说话人语调的变化，同时更好地理解声音与动作的配合。在 OpenAI 分享的一段视频中，该公司展示了 GPT-6 Astra 的这一能力。（英文原文在此处截断）",
    },
    "545bcac55ec9494d4820b79e64b1864e": {
        "title": "Anthropic 新论文中几乎所有情景都在 2029 年前走向 AI 能力爆发",
        "summary": "Anthropic 的经济学家与一位斯坦福大学教授用经济模型研究了近期 AI 进展的加速态势。他们发现，若不采取有针对性的减速措施，AI 模型最早可能在 2028 年底就大幅超越人类专家。即便冻结算力，一旦 AI 开始自我强化，也几乎无法阻止其发展。",
    },
    "c51350fbfde8889e0d67e826fde8e498": {
        "title": "OpenAI 推出 GPT-6.3 Astra，具备原生音频与视频感知能力",
        "summary": "OpenAI 于 2026 年 12 月 11 日推出 GPT-6.3 Astra。随着该模型在 ChatGPT 与 Codex 中逐步推送，原生音频与视频感知能力将面向 Plus、Pro、Business、Edu 和企业用户开放。Astra 将声音直接转为模型处理的数据单元——token，并对视频帧进行联合压缩，而非逐帧单独处理。OpenAI 表示，由此减少的 token 用量让长视频分析变得更快、更经济。",
    },
    "f5c54ee56f5df1ce72ed67a49ddd0c2f": {
        "title": "Midjourney 携 AI 图像生成器 V9 重大更新回归",
        "summary": "Midjourney 正将全部用户迁移至 V9。这一图像模型可处理更长的提示词、生成排版文字与图表，并为复杂任务提供「思考模式」。此次更新还包括全新的 4K 放大器，以及能让面部保持一致性的编辑模型。伴随 V9 一同上线的还有重新设计、带实时预览的网页界面。",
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
        iid = it.get("id", "")
        if iid in BY_ID:
            eng = it.get("title", "")
            fin = BY_ID[iid]
            it["title_zh"] = fin["title"]
            it["summary_zh"] = fin["summary"]
            it["translated"] = True
            it["method"] = "manual"
            # 同步三层覆盖表（键为英文原标题，取自 news.json）
            titles[eng] = fin["title"]
            summaries[eng] = fin["summary"]
            hit += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表标题 %d / 摘要 %d 条"
          % (hit, len(titles), len(summaries)))


if __name__ == "__main__":
    main()
