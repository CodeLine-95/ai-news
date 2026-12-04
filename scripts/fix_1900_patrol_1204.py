# -*- coding: utf-8 -*-
"""19:00 巡检：定稿本轮新增 7 条 NLLB 机翻硬伤。

19:00 整点抓取新增 9 条。机翻把 Greenlight→绿灯、AI-Generated Math 标题
主句整句丢失、Qwen4-35B-A3B 摘要出现「斯 Qwen 团队 / 拥抱面积 / 以 0 美元」
等崩坏，语义与专名均已失真。本脚本把人工定稿合并进 data/ 的 JSON 覆盖表
并回填 news.json，随后由 scripts/regen_overrides.py 同步到代码层
manual_overrides.py（部署端 data/ 是持久卷，只有代码层能随发布生效）。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")
SUFFIX = ".bak.1900patrol1204"

FIXES = [
    {
        "title": "Alibaba Releases Qwen4-35B-A3B: Open-Weight MoE Model With 1M Context",
        "title_zh": "阿里巴巴发布 Qwen4-35B-A3B：支持 100 万 token 上下文的开放权重 MoE 模型",
        "summary_zh": (
            "阿里巴巴 Qwen 团队发布 Qwen4-35B-A3B，这是 Qwen4 家族首个开放权重模型，"
            "权重以 Apache 2.0 许可在 Hugging Face 与 ModelScope 上架。该模型为 MoE 架构，"
            "每 token 激活约 30 亿参数，可处理文本、图像与视频，原生支持 1,048,576 token"
            "（约 100 万）上下文。要点速览：35B 主参数、每 token 约 3B 激活；"
            "Hugging Face 统计约 38 亿激活参数、计入 n-gram 表后总参数约 560 亿；"
            "原生 100 万上下文。量化后可在单张 GPU 上运行，4-bit 需 20.5–24.7 GB 显存，"
            "24 GB GPU 或 Mac 即可运行；提供 BF16、FP8、GGUF 与 MLX 版本。性能上，"
            "在全部 8 项公开基准中击败稠密模型 Qwen3.8-27B，其中 5 项落后于 Qwen3.8-Flash-Next；"
            "最佳成绩为 DeepSWE v1.1 得 61.8 分，领先 Qwen3.8-Flash-Next 的 58.7 分；"
            "最弱项为 FrontierCode-AA 2.0 得 16.1 分，而 Qwen3.8-Flash-Next 为 27.1 分。"
        ),
    },
    {
        "title": "AWS Introduces Greenlight to Draft and Formally Verify Policies for AI Agents",
        "title_zh": "AWS 推出 Greenlight，用于起草并正式验证 AI 智能体策略",
        "summary_zh": (
            "AWS 已开启 Greenlight 预览。该服务可依据文档与执行轨迹起草智能体规则，"
            "通过自动推理进行校验，并在智能体之外强制执行已批准的策略。"
        ),
    },
    {
        "title": "AI-Generated Math Is Littered With Problems. Humans Are Trying to Fix It With AI",
        "title_zh": "AI 生成的数学解答问题百出，人类正尝试用 AI 加以修正",
        "summary_zh": (
            "研究人员开发了一套名为 HumanLean 的系统，可核查 AI 给出的数学解答，"
            "并确保其易于人类理解。"
        ),
    },
    {
        "title": "Alibaba's new open Qwen model runs tasks for $0.55, roughly 6x cheaper than its predecessor",
        "title_zh": "阿里巴巴新开放 Qwen 模型每项任务成本 0.55 美元，约为前代的六分之一",
        "summary_zh": (
            "Qwen 发布 Qwen4-35B-A3B——一款支持图像处理的开放语言模型，采用旗舰 Qwen4-Max 架构，"
            "350 亿参数中仅 30 亿激活。据 Artificial Analysis 评测，它是 150 亿参数规模以下"
            "最聪明的模型，每项任务成本 0.55 美元，约为 Qwen3.8-27B 的六分之一。"
            "权重可在 Ollama、vLLM 与 SGLang 上本地运行。"
        ),
    },
    {
        "title": "The Missing Layer in the Agentic AI Stack: Resilience",
        "title_zh": "智能体 AI 技术栈中缺失的一层：韧性",
        "summary_zh": (
            "设想一个智能体已在公司一线支持队列工作六个月。此时它清楚哪些客户仍在使用旧合同、"
            "工程部门在何时批准了哪些变通方案，以及各类升级问题该由谁处理。随后一次区域性宕机"
            "使其运行环境瘫痪，团队将代码重新部署到别处并让智能体恢复运行，希望一切如常。"
            "它仍能回答问题，却几乎忘掉了所有记忆。"
        ),
    },
    {
        "title": "Google AI Releases MedGemma 2: Open Medical AI Model With Tool Calling",
        "title_zh": "Google AI 发布 MedGemma 2：支持工具调用的开放医疗 AI 模型",
        "summary_zh": (
            "Google 发布 MedGemma 2，称其为面向健康 AI 开发者最先进的开放模型。MedGemma 2 "
            "是 Google 基于 Gemma 4 构建的开放医疗模型家族，可读取临床文本、影像与病历并调用工具。"
            "它提供两种规格：面向服务器的 26B 混合专家模型，以及面向手机与笔记本电脑的轻量 E4B 模型。"
            "实际转变在于从医疗问答迈向智能体工作流，例如 FHIR 病历查询、基于指南的评分编码，"
            "以及附带来源引用的回答。要点速览：26B MoE（总参数 252 亿、激活 38 亿）与 E4B"
            "（总参数约 80 亿、有效 45 亿）；已在 12.8 万 token 上下文下验证，26B 架构最高支持"
            "25.6 万 token。26B 在 BF16 下约需 58 GB 显存（建议 80 GB 以上 GPU）。"
        ),
    },
    {
        "title": "Azure HorizonDB Reaches General Availability with Vector Search and AI Functions Inside PostgreSQ",
        "title_zh": "Azure HorizonDB 正式可用，在 PostgreSQL 中集成向量搜索与 AI 功能",
        "summary_zh": (
            "微软宣布 Azure HorizonDB 在 13 个区域正式可用。该数据库兼容 PostgreSQL，"
            "采用计算与存储分离架构，距 Ignite 2025 预览发布已有一年。此次正式版新增数据库内 "
            "AI 函数与混合搜索能力；无服务器版 Fabric HorizonDB 进入预览，"
            "仍有若干运维功能尚未提供。"
        ),
    },
]


def merge(path, updates, suffix):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    shutil.copyfile(path, path + suffix)
    before = len(data)
    data.update(updates)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix] %s: %d -> %d" % (os.path.basename(path), before, len(data)))


def main():
    with open(NEWS, "r", encoding="utf-8") as f:
        news = json.load(f)
    items = news.get("items", [])
    title_updates = {}
    summary_updates = {}
    total_hits = 0
    shutil.copyfile(NEWS, NEWS + SUFFIX)

    for fix in FIXES:
        hits = [it for it in items if (it.get("title") or "").strip() == fix["title"]]
        if not hits:
            raise SystemExit("[fix] 未找到目标条目，终止: " + fix["title"])
        en = hits[0]["title"].strip()
        title_updates[en] = fix["title_zh"]
        summary_updates[en] = fix["summary_zh"]
        for it in hits:
            it["title_zh"] = fix["title_zh"]
            it["summary_zh"] = fix["summary_zh"]
            it["translated"] = True
            it["method"] = "nllb+manual"
            total_hits += 1

    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(news, f, ensure_ascii=False, indent=2)
    merge(T_JSON, title_updates, SUFFIX)
    merge(S_JSON, summary_updates, SUFFIX)

    import report
    report.main()
    print("[fix] 已回填 %d 条并重建摘要报告" % total_hits)


if __name__ == "__main__":
    main()
