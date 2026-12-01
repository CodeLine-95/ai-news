# -*- coding: utf-8 -*-
"""2026-12-01 23:00 巡检：定稿整点抓取新增 15 条中的 NLLB 机翻硬伤。

问题包括：品牌名错译（Supermicro→"超微软"、Anthropic Claude→"人类 Claude"、
Nvidia→"诺维迪亚"、Netomi→"网米"、Skild AI→"技能人工智能"）、
术语错译（context layer→"背景层"、raw storage→"原料存储"、
semantic exploration stalls→"语义探索站"、concierge→"托管员"）、
语句不通顺（altspark/YouTube/MERITgtm 标题）。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表。
"""
import json
import os
import re
from datetime import datetime

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES_BY_ID = {
    "725f848a74927f1679266ac849abcf52": (
        "初创公司 altspark 推出面向无数据团队企业的平价 AI 上下文层",
        "总部位于匹兹堡的初创公司 altspark Inc. 于今日推出一套托管的数据集成与上下文平台，"
        "让中小企业无需聘请专业工程师，即可将 AI 工具建立在本企业数据之上。",
    ),
    "a40ba999d68f3803ee368925e84a021a": (
        "NVIDIA 披露为 SpaceX 卫星设计、明年发射的 AI 服务器",
        "NVIDIA 表示其与 SpaceX 合作共同设计了一套全新的 Kyber Galaxy AI 服务器配置，"
        "可在太空中连接 72 块 NVIDIA Rubin GPU 与 36 颗 Vera CPU。"
        "双方称其在体积仅为地面服务器三分之一的封装内实现了同等计算密度，"
        "专为无缆、耐辐射的卫星数据中心打造，通过液冷回路与可展开散热器将热量排入太空真空。"
        "Kyber Galaxy AI 系统将成为 SpaceX「Starmind 计划」的一部分——"
        "该计划拟发射多达 100 万颗 AI 数据中心卫星组成的星座。",
    ),
    "a0142e2effa53d019c7c063324d45342": (
        "美国国家综合癌症网络推出仅基于指南的 AI 聊天与付费导航层",
        "癌症中心联盟美国国家综合癌症网络（NCCN）于 2026 年 12 月 1 日宣布，"
        "已在 NCCN 指南导航器中新增 AI 聊天功能，推出每年 180 美元的 Navigator Plus AI 订阅，"
        "并引入一套将指南内容连接至外部平台的工具。"
        "用户可用对话方式提出关于临床问题或特定患者情境的疑问，而不必构建结构化检索。",
    ),
    "eae6a72dbac6a7fb3b23ff151e7cf3e5": (
        "AI 经济需要电工，而你的分析师变不成电工",
        "在关于 AI 取代人类工作的种种讨论中，我们忽略了维持 AI 运转需要多少人力——"
        "其中许多人从未写过一行代码。我在 2015 年开设 SPECTRAFORCE 旧金山办事处时，"
        "科技圈的人才话题还集中在软件工程师，以及你能以多快速度招到他们。"
        "科技巨头在员工福利上竞相加码，甚至提供睡眠舱来吸引顶尖人才，"
        "伴随的是在电脑前漫长而艰辛的夜晚。",
    ),
    "94528499833f12a8d095a209d9b04a2c": (
        "Supermicro 在 1U VAST DBox 中装入 2.95PB 原始存储，面向 AI",
        "Supermicro 于 2026 年 12 月 1 日宣布推出一款 1U（单机架单元）全闪存存储服务器，"
        "与 VAST Data 共同设计，用于运行 VAST AI 操作系统，"
        "为大规模 AI 与企业工作负载提供 2.95PB 原始容量。"
        "此次发布延续了两家公司多年的合作，并将 DBox 纳入 Supermicro 的数据中心构件解决方案产品组合。",
    ),
    "0ed7c5e005c4d965e3a329a205467460": (
        "AWS 将通过 AI 工厂在客户数据中心提供 Claude",
        "据 TechCrunch 于 2026 年 12 月 1 日报道，亚马逊云科技（AWS）与 Anthropic 在 AWS re:Invent 上宣布，"
        "企业将首次能够通过 AWS AI 工厂与 Amazon Bedrock 在自己的数据中心运行 Claude。"
        "两家公司还宣布推出面向 Amazon Bedrock 的 Claude 托管智能体，"
        "让企业可在自身 AWS 基础设施内基于 Claude 运行智能体。"
        "本地部署版 Claude 尚待推出，目前并未正式商用。",
    ),
    "afe7dfbdf5449a0255fe20ee50a96b40": (
        "语义探索陷入停滞之际，闭环 LLM 系统仍在不断添加新词",
        "根据 2026 年 12 月 1 日发表于《自然·机器智能》的一项同行评审研究，"
        "成组的大语言模型会不断引入新词，而其交互却始终局限在日益狭窄的语义范围内。"
        "Weiyi Kong、Shiyang Lai、Jinghua Piao 与 James Evans 在 10 个基础模型、73 种条件下发现了这一规律。",
    ),
    "4d90ae5249e67eddd5eb4399db963a9c": (
        "Skild AI 在礼宾测试中用沙箱隔离智能体编写的机器人代码",
        "Skild AI 于 2026 年 12 月 1 日宣布，正在测试一套基于 OpenShell 的机器人安全框架，"
        "由智能体编写的代码控制，并以一台 Dexmate 移动机器人充当办公室礼宾。"
        "该设计旨在让编码智能体处理计划外的请求，同时避免其无限制访问机器人文件、网络连接或硬件保护机制。"
        "问题出现在部署之后：车队运营方无法预判每一个请求，也无法预知每个物体会出现在哪里。",
    ),
    "28b49e8d345e4f472ba5c0f875f92db5": (
        "Netomi 推出智能体数字体验工作室，让网站适配每一位客户",
        "智能体客户体验初创公司 Netomi Inc. 今日宣布推出 Agentic Digital Experience Studio，"
        "这一新平台基于 OpenAI Group PBC 的模型构建，"
        "旨在让大型企业实时调整其网站与应用，以适配每一位客户。",
    ),
    "9be809a2e7047312a0a9a3749236bb04": (
        "Ambi 的可编辑人物画像让 AI 记忆接受检验",
        "Mistlabs 表示，Ambi 可以推断说话者身份，并允许用户编辑已被记住的事实。"
        "此次更新引出一个独立问题：原始记录中还保留着什么。",
    ),
    "6e78a9cf9d842f7cf8f2d9493da1bb74": (
        "MERITgtm 结束隐身状态，以 AI 打通销售战略与执行",
        "MERITgtm 正在推出一个 AI 平台，旨在识别相互冲突的市场进入假设，"
        "保持销售材料同步，并将规划与通话辅导联系起来。",
    ),
    "7b462748596ecc53b945b606f2aa589f": (
        "2027 年银行业 AI：智能体将在更严格的交易管控下进入运营",
        "一名助手发现两条银行记录之间存在不一致，并提出了更正建议，其解释令人信服。"
        "真正的问题是：是什么让这项更正成为现实——一份源记录、一次审批、"
        "一项独立限额，抑或仅仅是模型对自身判断的信心。"
        "这种从「解释」到「承诺」的转变，将塑造 2027 年的银行智能体。",
    ),
    "e0dd88e2347508ea62a033a05c1c6434": (
        "AWS 首次让 Anthropic Claude 可在客户本地数据中心运行",
        "通过成为 AWS 全托管 AI 工厂基础设施中的一个选项，"
        "Anthropic 首次将 Claude 部署到其客户自己的数据中心。",
    ),
    "04560deccddbbba8fd966fca34781164": (
        "FoodMarble 融资 890 万美元，用呼气检测与 AI 解码肠道微生物组",
        "这家初创公司提供一款联网呼气检测设备与应用，"
        "让用户在家即可了解自身肠道对食物的反应，"
        "同时还提供一款供全美医疗专业人员使用的临床设备。",
    ),
    "5979bd550b5ab3874784ac5ecbca9f5c": (
        "YouTube 借助 AI 让年终回顾变得极其个性化",
        "YouTube 的开发团队大量依赖 AI，从海量数据中构建叙事，"
        "例如在用户的观看历史中发现规律；同时他们也努力不让这种体验让人感到毛骨悚然。",
    ),
}


def put_override(path, key, value):
    data = {}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    data[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def upsert_py_dict(src, var_name, mapping):
    marker = var_name + " = {"
    if marker not in src:
        return src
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

    # 同步状态时间戳
    now = datetime.now()
    data["last_update"] = now.strftime("%Y-%m-%dT%H:%M:%S")
    nxt = now.replace(minute=0, second=0, microsecond=0)
    if nxt <= now:
        nxt = nxt.replace(hour=(nxt.hour + 1) % 24)
    data["next_update"] = nxt.strftime("%Y-%m-%dT%H:%M:%S")
    print("last_update:", data.get("last_update"), "next_update:", data.get("next_update"))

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
