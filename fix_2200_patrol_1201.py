# -*- coding: utf-8 -*-
"""2026-12-01 22:00 巡检：定稿整点抓取新增 10 条中的 NLLB 机翻硬伤。

问题包括：品牌名错译（Mint Security→"美联储安全"、Salt Labs→"盐实验室"、
Overture Maps→"美国地图基金会"、Missionforce Foundry→"使命力创建厂"）、
术语错译（Series A→"创业 S 系列 A"、account takeover→"账户收购"、
MCP→"模型语境协议"、sets and reps→"组件和重组"、air-gapped→"空隙"）、
数字单位错译（$20 billion→"20 亿美元"）。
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
    "cffa5f2a845d6e4aad508ceb4f5950b2": (
        "Mint Security 宣布完成 3500 万美元融资及 A 轮，发力 AI 智能体安全",
        "Mint Security 于 2026 年 12 月 1 日宣布结束隐身状态，获得 3500 万美元资金，"
        "并推出一个用于发现、监控和保护企业系统中 AI 智能体的平台。"
        "Accel 另行宣布了该初创公司的 A 轮融资，称其自种子轮起就一直支持 Mint，"
        "并在最新一轮增加了投资。Mint 将 Accel、Dell Technologies Capital 和 Picture Capital 列为支持者。",
    ),
    "7f401c0514e99b998b81400619cc5896": (
        "WHOOP 收购 AI 初创公司 Motra 后推出 MotionTrace",
        "WHOOP 于 2026 年 12 月 1 日推出 MotionTrace——一项 AI 驱动技术，"
        "可识别 200 多种力量训练动作，并自动记录组数与重复次数，无需手动记录。"
        "该功能计划于 2027 年 2 月通过 WHOOP 应用向会员推出。公告还披露 WHOOP 收购了 AI 力量训练公司 Motra。",
    ),
    "6c2792c069e606850ce47a6c4c419d05": (
        "Salt Labs 详述 MCP OAuth 中的一键式账户接管路径",
        "Salt Labs 于 2026 年 12 月 1 日发布研究，显示三家大型在线服务的模型上下文协议（MCP）集成中，"
        "OAuth 实现缺陷可能导致一键式账户接管。这些匿名的云协作、社交媒体和支付服务合计服务数亿用户。"
        "相关问题已通过协调披露机制上报，并应相关公司要求删除了可识别细节。",
    ),
    "524a8e4a9c5396d69c18164f0aba7286": (
        "投资者对估值及 135 亿美元亏损存疑，OpenAI 难以完成 200 亿美元融资",
        "据报道，在 Anthropic 创纪录的 1000 亿美元 IPO 之后，投资者态度犹豫，"
        "OpenAI 正难以完成 200 亿美元融资。其目标估值从 1.4 万亿美元降至 1.25 万亿美元，"
        "截止期限也被延长。与此同时，据报道 OpenAI 每季度支出 135 亿美元，几乎是 Anthropic 的 24 倍。",
    ),
    "906ea062a7ecf1c2c9da4944e72f9f76": (
        "欢迎来到消费经济：AI、SaaS 与云在此融合",
        "周一早晨，你收到财务总监一封紧急邮件，问题很简单："
        "「本季度我们在 AI 上花了多少钱，下季度又将花多少？」这本该很简单。"
        "但在大多数组织中，答案因询问对象不同而大相径庭。没有人掌握全貌。"
        "这是因为每个团队都从自己的视角看待 AI 支出。",
    ),
    "7db095ce5992e79526ac9d7c7a897421": (
        "Salesforce 推出面向机密工作负载的主权 AI 平台",
        "Salesforce 于 2026 年 12 月 1 日推出 Missionforce Foundry——一个面向政府、"
        "国家安全及受监管组织的主权 AI 平台，可在其自身安全边界内训练专用模型、构建智能体与应用。"
        "该平台支持机密部署、气隙部署和边缘部署。客户保留对其模型权重和知识产权的所有权。",
    ),
    "d5f0b3944e46b6c80ddf3cd5cb647321": (
        "诺基亚在体育场机器人与停车视频分析中试验 AI-RAN",
        "诺基亚于 2026 年 12 月 1 日宣布，其与 NVIDIA 和 T-Mobile 的合作已将 Vaidio 的停车分析"
        "和 Serve Robotics 的交互式机器人引入洛杉矶 AEG 的 Dignity Health 体育公园，"
        "机器人在 AI-RAN 上的响应速度是使用云处理时的两倍。"
        "这项工作体现了「物理 AI」——即 AI 系统能够理解、推理物理世界并与之交互。",
    ),
    "9ac20fb91bae4decb0f2e1b15454192b": (
        "Salesforce 的 Missionforce Foundry 让政府及受监管客户构建自主掌控的定制智能体",
        "处理机密情报或国家安全行动的政府机构不能冒险将此类敏感信息转移到公共云，"
        "但他们仍希望利用这些数据开展人工智能应用。",
    ),
    "f616d9ed22638c1426ef6b510439b65a": (
        "Overture Maps 基金会为 NVIDIA GeoNeMo 智能体提供地图数据支撑",
        "Overture Maps 基金会在 2026 年 12 月 1 日的 NVIDIA GTC DC 上宣布，"
        "将向 NVIDIA GeoNeMo 提供 43 亿个可追溯的地理空间要素，"
        "让开发者的 AI 智能体对物理建筑、道路和地点拥有统一参照。"
        "NVIDIA 的 GeoNeMo 公告介绍了一套开放工具包，旨在加快地面与在轨的卫星数据分析。",
    ),
    "a2ed34448d00868919d34fb974c89e15": (
        "通过 AI 检测与响应保障企业安全",
        "一位销售经理要求 AI 智能体准备客户简报。它搜索内部文件、客户关系管理（CRM）系统和邮件线程，"
        "然后调用生产力工具并总结结果。结果看起来可信，但没人能解释智能体使用了哪些文件、身份、"
        "应用或权限，也不清楚它是否越过了批准的边界或暴露了敏感信息。"
        "在第一波 AI 采用中，安全负责人关注的是数据泄露、知识产权暴露和可靠的模型输出，"
        "但 AI 智能体带来了新要求：组织必须保护那些会采取行动的系统，而不只是生成答案。"
        "运行在终端上的智能体收到一个请求，就会引发一连串事件，"
        "而大多数安全控制只能看到这条链条的片段。这种转变已经在发生。",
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

    # 修正 22:00 整点抓取后 last_update 未同步的问题
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    old_lu = data.get("last_update")
    data["last_update"] = now
    data["next_update"] = (datetime.now().replace(minute=0, second=0, microsecond=0).replace(hour=23)).strftime("%Y-%m-%dT%H:%M:%S")
    print("last_update:", old_lu, "->", data["last_update"])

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
