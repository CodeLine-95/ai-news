# -*- coding: utf-8 -*-
"""23:00 巡检补充：定稿 23:10 批次的 3 条 NLLB 机翻硬伤。

重启服务时额外抓取引入的 23:10 批次中，3 条存在明显硬伤：
- AWS Marketplace：定语语序错乱（「合作伙伴公司可以找到和部署解决方案的 AWS 市场」）；
- Anthropic CEO：人名不统一（阿莫迪/爱莫迪）、「递归自我改善」术语错误、引号错位；
- K4Connect：「资金轮」「高级生活」「这轮比赛」「第六个」均为 round/senior living/first six 的误译。

沿用定点定稿，写入 news.json + 两覆盖表 + 报告，再同步代码层覆盖表。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2300patrol1204p2"

FIX = {
    "How AI and emerging applications are reshaping enterprise software procurement: Inside the AWS Marketplace Series": {
        "title_zh": "AI 与新兴应用如何重塑企业软件采购：走进 AWS Marketplace 系列",
        "summary_zh": (
            "AWS Marketplace 让企业能够查找并部署来自 Amazon Web Services Inc. 合作伙伴的解决方案，"
            "它也为软件增长的方向提供了路线图。"
            "2025 年 7 月，AWS 在 Marketplace 中新增了 AI 智能体与工具专区，"
            "这一品类随即快速增长。"
        ),
    },
    "Anthropic’s CEO is still calling for someone to put the brakes on AI": {
        "title_zh": "Anthropic 首席执行官仍在呼吁有人为 AI 踩下刹车",
        "summary_zh": (
            "Anthropic 首席执行官达里奥·阿莫迪（Dario Amodei）再次呼吁放缓 AI 开发，"
            "尽管该公司仍在稳步发布新的前沿模型。"
            "在周一发布的一篇长文中，阿莫迪提出了监管前沿 AI 的立法设想，"
            "其中包括对使用 AI 开发下一代模型设置「速度限制」。"
            "阿莫迪表示，这一速度限制有助于防止所谓的递归自我改进——"
            "即 AI 模型在「无需任何人类干预与理解」的情况下自主创造出下一代模型。"
        ),
    },
    "K4Connect Raises $8M Funding Round to Expand Senior Living AI Tools": {
        "title_zh": "K4Connect 完成 800 万美元融资，扩展老年生活 AI 工具",
        "summary_zh": (
            "K4Connect 于 2026 年 11 月 19 日宣布完成由 Memento Growth Partners 领投的 800 万美元融资。"
            "这笔资金将用于产品开发、客户增长以及 AI 能力建设，"
            "帮助老年生活服务团队把信息转化为行动。"
            "此前，K4Connect 在费城举行的 LeadingAge 年会上推出了首批六款交互式 AI 智能体。"
        ),
    },
}


def backup(path):
    if os.path.exists(path):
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
            it.pop("needs_retranslate", None)
            it.pop("retranslate_attempts", None)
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；两覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
