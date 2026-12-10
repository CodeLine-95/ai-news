# -*- coding: utf-8 -*-
"""2026-12-11 04:00 例行巡检：定稿本轮 03:59 整点抓取新增的 10 条 NLLB 机翻硬伤。

本轮新增 10 条英文资讯（均 method=nllb），逐条核对英文原文后定稿。
典型硬伤：
  - Platform One → 「平台之一」（专有平台名）
  - SageMaker Lineage / Glue → 「线条」/「粘贴」（产品名与术语）
  - model weights → 「模特权重」（应为模型权重）
  - Nvidia → 「纳维迪亚」（通用译名英伟达）
  - reinforcement learning → 「增强学习」（应为强化学习）
  - training → 「培训」（应为训练）
  - 10:30 a.m. → 「凌晨 10 点 30 分」（应为上午）
  - Ciena/Panos Panay/Bloomberg 等专名音译失真。
定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Amazon will release mobile AI gadgets in 2027. Customers “want it,” Panay says.": {
        "title": "亚马逊将于 2027 年推出移动 AI 设备，Panay 称客户「想要它」",
        "summary": "亚马逊设备与服务高级副总裁 Panos Panay 告诉彭博社 Power On 播客，亚马逊明年「肯定」会进军移动 AI 设备领域。Panay 没有具体说明亚马逊正在探索哪类移动 AI 设备，但称公司未来几年计划推出「一大批新设备」，并指向「不同的产品形态」。他说：「毫无疑问，我们正在带来的智能体能力——以及即将进入家庭场景中核心 Alexa 的更深层推理——现在需要转化为口袋设备中的更深层推理与智能体能力。我们的客户在要求这个，他们想要它。」",
    },
    "Nvidia Plans to Retain Ownership of AI Systems at Smaller Clouds": {
        "title": "英伟达计划在小型云服务商处保留 AI 系统所有权",
        "summary": "据 CNBC 2026 年 12 月 10 日报道，英伟达计划向较小的云服务商提供完整的 AI 系统但不出售，在系统使用寿命内保留所有权，以便监测其位置和使用者。首席执行官黄仁勋在 CNBC 获取的书面证词中披露了这一提案，该证词用于当天闭门的众议院情报委员会听证；参与的服务商将被要求向英伟达披露其最终客户。",
    },
    "NVIDIA Details 72 Public Datasets Behind Nemotron Model Training": {
        "title": "英伟达详解支撑 Nemotron 模型训练的 72 个公开数据集",
        "summary": "英伟达发布了一份综合指南，列出用于训练 7 个 Nemotron 3 和 3.5 模型的 72 个公开 Hugging Face 数据集，为开发者提供该系列模型所用经过过滤的网络文本、代码、合成对话与强化学习任务的统一图谱。2026 年 12 月 10 日的文档也划定了边界：所发布的数据只是训练材料的子集，图像发布包含的是注释和指向源图像的链接，而非图像本身。",
    },
    "Black Forest Labs releases Flung 8B, its first language model built with its Flux image-generation technique": {
        "title": "黑森林实验室发布 Flung 8B，这是其首个运用 Flux 图像生成技术打造的语言模型",
        "summary": "黑森林实验室发布了其首个语言模型 Flung 8B。它不像传统模型那样一次写一个词，而是像图像生成器一样从噪声中「塑造」文本。这家位于弗莱堡的公司称，该模型每次生成可产出多达 6.5 个 token，质量损失低于同类扩散模型。长期目标：打造一个同时处理文本与图像的单一模型。",
    },
    "Google’s new Gemini transcription models are built right into the app": {
        "title": "谷歌新款 Gemini 转录模型直接内建于应用中",
        "summary": "谷歌表示，正推出两款用于音频转录的新 AI 模型，并可在 Gemini 应用内直接使用。据谷歌介绍，这两款模型——Gemini Transcribe Live 1 与 Gemini Transcribe 1——「准确率更高」，允许用户添加多达 1,000 个自定义术语。谷歌对新转录模型的描述如下：Gemini Transcribe Live 1 面向实时流式级联语音智能体和实时电话通话（8kHz 电话），并能更强地识别简短、嘈杂的口头回答和字母数字。",
    },
    "Getty Images Loses UK Copyright Appeal Over Model Weights": {
        "title": "因模型权重问题，盖蒂图片社在英国版权上诉中败诉",
        "summary": "英格兰及威尔士上诉法院于 2026 年 12 月 10 日上午 10 点 30 分远程作出判决，一致驳回盖蒂图片社针对 Stability AI 的上诉。法院裁定，以电子方式传输的 Stable Diffusion 模型权重不属于英国禁止进口或交易侵权复制品规则下的「物品」，且只有当某一物品由受保护作品的全部或实质部分构成或包含其复制件时，才符合这些规则。",
    },
    "AWS Brings SageMaker AI Assets and Lineage to Glue Data Catalog": {
        "title": "AWS 将 SageMaker AI 资产与血缘信息引入 Glue 数据目录",
        "summary": "AWS 客户现在可以在 AWS Glue Data Catalog 中编目 SageMaker AI 模型、特征组、评估器与数据集，随后在 SageMaker AI Studio 中与现有 Glue 表一起搜索和复用。AWS 于 2026 年 12 月 10 日宣布这项集成，编目功能由管理员启用，而非默认开启。",
    },
    "Perplexity Adds Chromium Browser Control to Its Agent API": {
        "title": "Perplexity 为其智能体 API 增加 Chromium 浏览器控制能力",
        "summary": "Perplexity 于 2026 年 12 月 10 日为其智能体 API 加入 Chromium 浏览器，让开发者能够构建可操作那些需要先点击、填写表单或执行其他动作才能呈现信息的网页的智能体。该浏览器主要以结构化文本形式呈现页面，无需每一步决策都截图，最新的 high、xhigh 和 ultra 推理档位默认包含该功能。沙盒定价已涵盖浏览器使用，不另行收费。",
    },
    "US Air Force Limits Platform One Access After Chinese Code Findings": {
        "title": "发现中国代码后，美国空军限制对 Platform One 的访问",
        "summary": "路透社 2026 年 12 月 10 日报道，据两名知情人士透露，美国空军已限制对其旗舰软件交付平台 Platform One 的访问。此前美国情报部门披露部分程序中出现中国公司代码，但路透社无法证实这一发现是否导致了该限制。",
    },
    "UK court rules an AI model trained on copyrighted photos isn't itself a copyright violation": {
        "title": "英国法院裁定：用受版权保护照片训练的 AI 模型本身不构成侵权",
        "summary": "盖蒂图片社针对 Stability AI 的英国版权上诉败诉。上诉法院一致裁定，模型权重中不含训练材料的复制件——既然没有复制件，就不存在侵权复制件。不过，这一裁决远非 AI 与版权之争的定论。",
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
    print("覆盖表规模：标题 %d / 摘要 %d" % (len(titles), len(summaries)))


if __name__ == "__main__":
    main()
