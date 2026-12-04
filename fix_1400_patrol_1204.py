# -*- coding: utf-8 -*-
"""14:00 例行巡检：人工定稿 4 条 NLLB 误译条目。

本轮整点抓取新增 2 条；连同早间遗留的 2 条硬伤一并定点定稿：
- Panthalassa 被译成「塔拉萨」，Series B Plus 被译成「B 系列 Plus」；
- MiniMax（品牌名）被译成「迷你 Max」，MoE 模型被译成「型号」；
- 「failed me」被直译为「失败了我」；
- Koah / Sail（公司名）被译成「科和帆」，alpha 被译成「阿尔法」。

全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：
基于英文原文重写标题与摘要，写入 news.json 与两覆盖表，
再同步重建报告。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "1400patrol1204"

FIX = {
    "Panthalassa Raises $250M Series B Plus to Speed Ocean Node Deployment": {
        "title_zh": "Panthalassa 完成 2.5 亿美元 B+ 轮融资，加速海上清洁能源节点部署",
        "summary_zh": (
            "Panthalassa 的 Garth Sheldon-Coulson 于 2026 年 12 月 3 日宣布，公司已完成 "
            "2.5 亿美元的 B+ 轮加速融资，用于加快海上清洁能源节点的部署。Ocean-3.1 正在部署，"
            "Ocean-3.2 与 Ocean-3.3 紧随其后。Resilience Reserve、ARENA Private Wealth、"
            "8090 Industries 及 Hanwha Asset Management（美国）有限公司领投本轮。"
        ),
    },
    "Meet MiniMax M4: A 2.74T Open-Weight MoE Model Built for Chip Limits": {
        "title_zh": "MiniMax M4 登场：为算力受限芯片打造的 2.74T 开源权重 MoE 模型",
        "summary_zh": (
            "MiniMax 发布 MiniMax M4——一款原生多模态混合专家（MoE）模型，总参数量 2.74 万亿，"
            "每 token 激活 660 亿参数，支持 100 万 token 上下文。对开发者而言，M4 专为在 HBM "
            "远少于英伟达旗舰芯片的加速器上高效运行而设计。该模型已上线 MiniMax API，输入价格为"
            "每百万 token 0.80 美元，输出为 3.10 美元。要点速览：规模为 2.74 万亿总参数、每 "
            "token 激活 660 亿参数、100 万 token 上下文；可运行于数据中心超级节点（华为昇腾 "
            "950DT、振武 M890），采用 FP4 路由专家，KV 缓存可存放于 SSD，官方未公布最低显存要求。"
            "性能方面，在已公布的 30 项基准测试中有 27 项取得最佳开源权重成绩，但编程能力仍落后于"
            "顶尖闭源模型；最佳成绩为 Frontier Finance 64.1，高于 Claude Opus 5.5（57.2）与 "
            "GPT-6.2 Sol（47.0）；最弱项为 Terminal Bench 4.1，得分 56.6，落后于开源模型 "
            "Kimi K3.1 Pro（68.2）。"
        ),
    },
    "My AI shopping agent failed me on Black Friday": {
        "title_zh": "黑色星期五，我的 AI 购物智能体让我失望了",
        "summary_zh": (
            "在假日购物季来临前，科技公司推出了面向消费者的机器人，可读取用户邮件、浏览网页，"
            "并声称能替用户下单。其承诺是：AI 可以搜索商品、在零售商网站完成结账流程，并在用户"
            "批准支出后自主完成购买。刚刚过去的黑色星期五与网络星期一，堪称首次检验这些 AI "
            "智能体实力的「购物超级碗」——结果它们几乎没激起什么水花。"
        ),
    },
    "Koah and Sail Open an Alpha for Ad-Funded AI Inference": {
        "title_zh": "Koah 与 Sail 开放广告资助 AI 推理服务的限量测试",
        "summary_zh": (
            "Koah and Sail Research 开放了美国地区限量 alpha 测试的申请。该计划以广告收入抵扣"
            "合规模型的推理费用，面向已上线运营的消费级 AI 应用。"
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
