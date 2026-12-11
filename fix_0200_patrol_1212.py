# -*- coding: utf-8 -*-
"""2026-12-12 02:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

02:00 整点抓取新增 5 条英文资讯（method=nllb），逐条核对英文原文后定稿。
典型硬伤：Cerebras→「脑电脑」、Delightful AI→「愉快的 AI」、
$12.5M Seed→「1250 万美元的种子」、North.cloud→「北云公司」、
Inkling 2 Small→「Inkling 2 小」等。
定稿后写三层：JSON 覆盖表 + news.json + 代码层 manual_overrides.py（由
scripts/regen_overrides.py 从 JSON 表再生成），保证线上与本地一致、重启后
不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Alibaba's Qwen team unveils Qwen-SVG, an AI model that generates images, animation, text, and sound as code": {
        "title": "阿里 Qwen 团队推出 Qwen-SVG：可用代码生成图像、动画、文字与声音的 AI 模型",
        "summary": "阿里 Qwen 团队推出 Qwen-SVG——一款完全以代码生成卡通场景的 AI 模型，可一并产出画面、动画、字幕与声音。它不依赖内部数值表征，而是采用 SVG 和名为 CodeAudio 的自定义音频格式，每个元素都保持可编辑。团队尚未公布该模型的基准测试或技术细节。",
    },
    "Cerebras Starts Limited Cloud Preview for Inkling 2 Small": {
        "title": "Cerebras 为 Inkling 2 Small 开启限量云端预览",
        "summary": "开发者迎来新的托管选项：Cerebras Cloud 通过兼容 OpenAI 的 API 提供 Thinking Machines Lab 的 Inkling 2 Small 多模态推理模型，供处理文本与图像的智能体使用。Cerebras Systems 于 2026 年 12 月 11 日表示，限量预览含免费试用，持续到 2027 年 1 月 13 日，据称输出速度最高达每秒 2000 个 token。该 API 使用的模型 ID 为 inkling-2-small。",
    },
    "Matt Biringer, Co-Founder and CEO of North.cloud – Interview Series": {
        "title": "North.cloud 联合创始人兼 CEO Matt Biringer 访谈",
        "summary": "Matt Biringer 是 North.cloud 的联合创始人兼 CEO。他在企业技术销售领域打拼 13 年（含在 SHI、CDI 与 Pure Storage 的任职经历）后，于 2023 年在车库里创办了这家公司。他帮助客户采购基础设施的经验，塑造了他聚焦简化云支出、并自动化把成本洞察转化为节省的工作方向。North.cloud 为管理云、AI 与数据基础设施支出的工程与财务团队提供 FinOps 平台。",
    },
    "Delightful AI Raises $12.5M Seed to Turn Private Records Into AI Training": {
        "title": "Delightful AI 完成 1250 万美元种子轮融资，将私人记录转化为 AI 训练数据",
        "summary": "Delightful AI 于 2026 年 12 月 11 日结束隐身状态，完成由 Nava Ventures 领投的 1250 万美元种子轮融资，用于把未发表的科学与临床记录转化为训练 AI 的模拟环境。这家初创公司瞄准公开数据集所遗漏的失败实验、罕见患者病例及其他工作记录，并由专家提供为 AI 成果打分所需的专业判断。",
    },
    "Artificial Intelligence & Accounting: What AI Can and Cannot Do (Yet) to Transform the Industry": {
        "title": "人工智能与会计：AI（尚）能做什么、不能做什么来革新行业",
        "summary": "在低风险的场景与工作流程中，我们很快就会采用 AI，但风险越高就越犹豫。让 AI 自动回复一封邮件？当然可以，只要能让收件箱清爽。让 AI 在你去开会前快速做张图发到 LinkedIn？没理由不这么做，只需几秒钟。但让 AI 为最新产品发布策划整场邮件营销活动，配上图片群发给全部客户联系人名单？也许还不行。",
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
