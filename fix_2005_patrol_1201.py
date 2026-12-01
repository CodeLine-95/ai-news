# -*- coding: utf-8 -*-
"""2026-12-01 20:05 巡检：定稿 20:00 整点抓取新增 9 条中的 NLLB 机翻硬伤。

问题包括：品牌名错译（Hut 8→"8 号庄"、Cerebras→"智能手机/脑系统"、
Valve→"门"、NVIDIA→"维迪亚"、Megaspeed→"梅加斯佩德唱片"）、
术语错译（wafer-scale→"波尺寸"、indie→"印度"、AI slop→"人工智能倾斜"）、
数量级与句式崩坏。沿用既有策略：人工定稿写入 data JSON + data 覆盖表 +
代码层覆盖表，防止下一轮被模型重译覆盖。
"""
import json
import os
import re

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES_BY_ID = {
    "a22e374edff27882f66195c10d94c64a": (
        "Hut 8 将在 18 年租约下自建 200 兆瓦 AI 数据中心",
        "Hut 8 于 2026 年 12 月 1 日宣布，已与一家未具名的前沿 AI 模型开发商"
        "签署一份为期 18 年、总额 72 亿美元的租约，并将启动其首个自建 AI 数据中心项目，"
        "依托约 200 兆瓦的现有已通电公用事业容量。该协议改变了 Hut 8 交付 AI 基础设施的方式："
        "由一家关联公司自行完成建设，而非依赖外部承包方承担整个项目。",
    ),
    "66bf856100213349c67010225301b9cd": (
        "Cerebras 将晶圆级引擎与 NVIDIA 配对，用于智能体推理",
        "Cerebras Systems 与 NVIDIA 于 2026 年 12 月 1 日宣布达成多年合作，"
        "在两家公司的系统之间分工处理智能体 AI 推理：NVIDIA GB300 NVL72 系统负责提示词处理，"
        "Cerebras CS-3 系统负责生成 token，NVIDIA Dynamo 负责协调两个阶段。"
        "联合工程涵盖推理软件与机架级系统；两家公司希望通过结合不同计算架构的异构设计，"
        "切入推理市场的高端区间。",
    ),
    "7966d9e2b8e1abb0adbdf549cf2f65dc": (
        "AI 垃圾内容泛滥，Valve 取消独立游戏展示活动",
        "Valve 取消了原定于 2027 年 2 月举办的 Steam Next Fest 活动，"
        "原因是公司难以应对「游戏及相关内容的大幅增加」。"
        "Valve 在公告中表示，面对大量涌入的游戏投稿，它需要时间改进构建审核流程，"
        "因此将重心转移，以确保 2027 年 6 月的 Next Fest 顺利举行。"
        "Steam 为期一周的 Next Fest 是独立开发者广受欢迎的展示平台，"
        "为即将发行的游戏提供数百个可试玩 Demo。",
    ),
    "f97dec12c2b5a07effb8760cdfce7363": (
        "NVIDIA 将 Groq 3 LPX 用于量子纠错解码",
        "NVIDIA 于 2026 年 12 月 1 日宣布，在其研究中，专为 AI 推理设计的硬件 Groq 3 LPX "
        "运行量子纠错解码算法时，准确率最高提升 5 倍、性能提升近 14 倍，"
        "同时将具备实际意义的量子应用所需的物理量子比特减少了 20% 以上。",
    ),
    "5e37f65e263ebd49ceba8f8d97524fe2": (
        "Akamai 推出 Agent Security，用于发现、治理和保护企业 AI 智能体",
        "云计算与安全公司 Akamai Technologies Inc. 今日推出 Akamai Agent Security，"
        "这是一项新产品，旨在帮助企业发现、治理和保护其构建与运行的 AI 智能体。",
    ),
    "3aee95dc53b59f25f737f9d2f9ca08fa": (
        "AWS 围绕 AI 编码智能体与托管后端重新设计 Amplify",
        "AWS 于 2026 年 11 月 30 日推出重新设计的 Amplify，"
        "将网站托管、PostgreSQL 数据库、用户身份验证以及用于数据库访问的自动生成数据 API "
        "整合到一项服务中。AWS 表示，只需一条命令，即可在不到一分钟内将代码部署为上线应用。"
        "此次重新设计在其开发者指南中被称为 Amplify Gen 3，专为使用 AI 编码智能体的开发者打造。",
    ),
    "34a5f0bf1aa2d61371c18884d430ed2d": (
        "马来西亚寻求美国协助识别英伟达 AI 芯片进口商",
        "据路透社 2026 年 12 月 1 日报道，马来西亚已要求美国提供进口先进英伟达 AI 芯片的公司名单，"
        "以协助防止这些芯片被转运至其他国家。贸易部长 Johari Abdul Ghani 在议会中披露了这一请求。"
        "Johari 表示，由于缺乏马来西亚芯片客户的完整记录，当局难以执行美国的新限制。"
        "「如果我们甚至不知道谁在进口这些芯片，他们怎么指望我们执法？」",
    ),
    "540302b1fe4dfa7388212abf2a8aa1f1": (
        "内部记录披露 Megaspeed 海外英伟达 AI 计算业务",
        "路透社 2026 年 12 月 1 日报道称，其审阅的内部文件详细记录了总部位于新加坡的 Megaspeed "
        "与受美国出口管制的英伟达 AI 硬件之间约 133 亿美元的合同、交易及其他协议。"
        "此前未公开的记录涵盖 2024 年与 2025 年的 110 项内部合同审批，"
        "涉及设备订单、客户定金、数据中心协议及贷款。",
    ),
    # 发布重启后首轮补抓的条目：标题「年度终点举措」生硬、摘要句式欧化
    "7eef18fcff0b7f917418c41742e18c7a": (
        "2026 年 AI 聊天机器人开发的七条年终总结",
        "2026 年即将收尾，正是回顾 AI 如何重塑各行各业与日常生活的好时机。"
        "其中，AI 聊天机器人经历了重大变化，深刻影响着用户的行为、态度与期待。"
        "两三年前还看似科幻的许多事情，如今已成为现实，并且仍在持续演进。"
        "让我们来看看正在重塑 AI 聊天机器人格局的最重要变化。",
    ),
}


def put_override(path, key, value):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    d[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def upsert_py_dict(src, dict_name, mapping):
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        pat = re.compile(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", re.M)
        body = pat.sub("", body)
    additions = ""
    for en, zh in mapping.items():
        additions += "\n    %r: %r," % (en, zh)
    return src[:start] + body.rstrip("\n") + additions + "\n" + src[end:]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    title_map, summary_map, n = {}, {}, 0
    for it in data.get("items", []):
        iid = it.get("id")
        if iid in FIXES_BY_ID:
            zh_t, zh_s = FIXES_BY_ID[iid]
            en_t = it.get("title")
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            title_map[en_t] = zh_t
            summary_map[en_t] = zh_s
            n += 1

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, zh in title_map.items():
        put_override(T_JSON, en, zh)
    for en, zh in summary_map.items():
        put_override(S_JSON, en, zh)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES", title_map)
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES", summary_map)
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    print("定稿条数:", n)
    report.main()


if __name__ == "__main__":
    main()
