# -*- coding: utf-8 -*-
"""18:00 例行巡检：人工定稿本轮新增 4 条误译条目。

沙箱休眠恢复后调度器首轮抓取补入 4 条新条目（14:50~17:00），
NLLB 对专有名词误译：Silent Waves→「沉默的波浪」、Ai2→「艾 2」、
engine→「发动机」、PRISM/False Heals 等术语直译失真。此处按原文逐条定稿。

定稿写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "1800patrol1203"

FIX = {
    "Silent Waves Raises €8 Million to Scale Quantum Readout Hardware": {
        "title_zh": "Silent Waves 融资 800 万欧元，扩大量子读出硬件产能",
        "summary_zh": (
            "这家法国公司正在格勒诺布尔附近建设洁净室，预计将低噪声量子比特读出放大器"
            "的产能提升五倍。"
        ),
    },
    "Article: Beyond Pass Rate: Scoring AI Test Automation on Reliability, Perception, and Intent": {
        "title_zh": "文章：超越通过率——从可靠性、感知与意图三个维度评估 AI 测试自动化",
        "summary_zh": (
            "PRISM 从三个维度为 AI 测试自动化打分：可靠性（时序是否正确）、"
            "感知（是否操作了正确的控件）与意图（判定结果是否与预期一致），"
            "而非单一的通过率。2026 年第四季度，六套 AI 系统在可靠性上全部达到或超过 "
            "Playwright，但没有一套做到完美的感知，且每套工具的意图维度都是最弱项。"
            "误修复（False Heals）需要单独统计上报。"
        ),
    },
    "NVIDIA Open-Sources Kumo Engine to Train GNNs on Relational Databases": {
        "title_zh": "NVIDIA 开源 Kumo Engine，可直接基于关系数据库训练图神经网络",
        "summary_zh": (
            "NVIDIA 开源了 Kumo Engine——一款直接在关系型数据上训练预测模型的引擎。"
            "Kumo Engine 是采用 Apache 2.0 许可的加速器，将相互关联的数据表以磁盘图形式存储；"
            "对每个实体，它会采样预测时间点之前的相关记录。其 Rust 核心 DiskGraph "
            "从本地 NVMe SSD（而非内存）读取这些邻域数据。当前 PyPI 版本为 kumo-engine 1.2.0。"
            "性能方面：在 2 至 4 跳查询下，热邻域检索比预热的 DuckDB 2.0.0 快 2.4 至 8.9 倍。"
        ),
    },
    "Ai2 Releases MolmoWeb 2: Open Visual Web Agents Trained With Reinforcement Learning RL": {
        "title_zh": "Ai2 发布 MolmoWeb 2：以强化学习训练的开放视觉网络智能体",
        "summary_zh": (
            "Ai2 发布了 MolmoWeb 2——包含 4B、9B 与 27B 三种规模的开放视觉网络智能体家族。"
            "MolmoWeb 2 读取浏览器截图并输出下一步操作，同时开放了模型权重、训练数据、"
            "训练代码与评估框架。对开发者而言，这意味着可以在 Apache 2.0 许可下审查、"
            "重新训练并自托管一个浏览器智能体。其 27B 与 9B 版本基于 Qwen 3.5 微调。"
            "运行要求：27B 在 BF16 下需 80GB 显存（Ai2 在 2 张 H100 上评估），9B 需 32GB，"
            "4B 需 16 至 24GB；官方未提供量化版本。"
        ),
    },
}


def backup(path):
    shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新")
    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
