# -*- coding: utf-8 -*-
"""1800 巡检：18:00 整点抓取新增 2 条（Unite.AI / n8n、Huawei），
NLLB 机翻出现「Microsoft 团队」「API 道」「华为详情恒星」等硬伤，
按原文人工定稿后回填覆盖表与数据文件。

用法：python3 scripts/fix_1800_patrol_1214.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIXES = [
    {
        "title": "N8n Adds Microsoft Teams, WhatsApp and API Channels to Agents Preview",
        "title_zh": "n8n 为预览版智能体新增 Microsoft Teams、WhatsApp 与 API 渠道",
        "summary_zh": (
            "现在，n8n 用户可将同一个 AI 智能体接入 Microsoft Teams 对话、WhatsApp 客户聊天，"
            "以及通过 API 接入自有软件。n8n 于 2026 年 12 月 14 日宣布这些渠道；全部已在稳定版中"
            "可用，智能体本身仍处于预览阶段，而引导式 Teams 配置在 n8n v3.6 中处于测试阶段。"
            "该智能体在这些界面中保持相同的工具、知识与审批规则，发布更新后会同步应用到智能体"
            "所连接的各处。"
        ),
    },
    {
        "title": "Huawei Details Stellar AI Automation for Enterprise Networks",
        "title_zh": "华为详解面向企业网络的 Stellar AI 自动化方案",
        "summary_zh": (
            "华为详细介绍了其 Stellar AI 自动驾驶网络（ADN）——一种企业网络架构，随着客户将"
            "智能体引入办公与生产环境，该架构使用 AI 智能体进行监控、安全与维护。在 2026 年 "
            "12 月 14 日发布的一份新闻稿中，该公司称其故障自愈覆盖了 95% 的场景，处理准确率达 "
            "95%，并由全天候网络智能体监控软硬件协同提供支持。"
        ),
    },
]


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
    for fix in FIXES:
        titles[fix["title"]] = fix["title_zh"]
        summaries[fix["title"]] = fix["summary_zh"]
    save(t_path, titles)
    save(s_path, summaries)

    data = load(n_path)
    n = 0
    for it in data.get("items", []):
        for fix in FIXES:
            if (it.get("title") or "").strip() == fix["title"]:
                it["title_zh"] = fix["title_zh"]
                it["summary_zh"] = fix["summary_zh"]
                it["translated"] = True
                it["method"] = "nllb+manual"
                n += 1
                break
    save(n_path, data)
    print("[fix] 人工定稿回填：覆盖表 %d 处 / news.json %d 条" % (len(FIXES), n))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
