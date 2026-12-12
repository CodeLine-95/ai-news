# -*- coding: utf-8 -*-
"""2026-12-12 09:00 巡检人工定稿：摘要覆盖表。"""

SUMMARY_OVERRIDES = {
    "Thinking Machines Releases Inkling 2 Mini Base, a 26.4B Open Base Model": "Thinking Machines Lab 发布 Inkling 2 Mini Base——其 Inkling 2 Mini 模型背后的预训练检查点。Inkling 2 Mini Base 是一个 260 亿参数的循环式混合专家模型，以 Apache 2.0 许可开放权重，已在 Hugging Face 和 Tinker 上架，支持采样与 LoRA 微调。其核心规格：总参数 260 亿，每次循环激活 34 亿、每 token 三次循环共激活 54 亿，训练窗口 51.2 万 token；已在单张 NVIDIA DGX Spark 上测试，建议 32GB 以上显存，检查点约 20GB（混合 NVFP4 与 MXFP8 精度）。基于它后训练得到的 Inkling 2 Mini 在 SWE-bench Verified（仅 bash）上得分 79.2%。Inkling 2 Mini Base 仅完成预训练，尚未经过监督微调、中期训练与强化学习。",
    "Trump Orders Civilian Agencies to Use SI for Cybersecurity": "美国总统唐纳德·特朗普已指示联邦民用机构使用其政府所称的「超级智能」（Super Intelligence，SI）模型与工具，识别并处置网络漏洞。白宫于 2026 年 12 月 11 日发布的备忘录为资产清点、风险评估和政策审查设定了最后期限，但文件本身并不直接执行其要求的整改或事件响应变更。",
    "Zoox co-founder’s newest project is a shape-shifting delivery robot": "由 Tim Kentley-Klay 联合创立的 Hyprlabs 公司表示，其致力于一种取消客户配送费的商业模式。（原文在此处截断）",
    "Adding GraphQL support to Datasette, and assembling queries with Datasette Agent (Advent Day 11)": "为 Datasette 添加 GraphQL 支持，并用 Datasette Agent 组装查询（Advent 第 11 天）：datasette-graphql 插件为 Datasette 增加一个 GraphQL 端点，让你对 SQLite 中的数据运行 GraphQL 查询。该插件的最新版本加入了对 Datasette Agent 的支持，可借助 AI 帮助构建 GraphQL 查询。演示视频展示了 datasette-graphql 与 Datasette Agent 的实际使用，其中包括新版 GPT-6.3 Astra 为作者误反规范化的鹈鹕数据想出创造性解决办法的片段。",
    "GPT-6.3 Astra": "GPT-6.3 Astra 推测是 OpenAI 2026 年最后一款旗舰模型？看起来它相当出色。OpenAI 自报的基准成绩强劲：在 Terminal-Bench 4.1 上，GPT‑6.3 Astra 得分高于 Gemini 4 Neon 与 Claude Fable 5.2，而每项任务成本仅为 Fable 的十分之一。Artificial Analysis 仍认为 Fable 5.2 Max 领先 GPT‑6.3 Astra Max 一分，但附注了成本因素：GPT‑6.3 Astra 相较 GPT‑6.2 Astra 提升 2 分，每任务仅多消耗约 4000 个输出 token；Claude Fable 5.2 为取得 1 分领先，每任务比 GPT‑6.3 Astra 多消耗约 23 万个输出 token。对 OpenAI 订阅用户与 API 用户而言，ChatGPT Plus、Pro 和 Business 用户的 GPT‑6.3 Astra 使用额度相比 GPT‑6.2 Astra 提升 3 倍，让更多用户能在更多工作中用上前沿模型。",
}
