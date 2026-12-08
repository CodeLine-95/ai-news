# -*- coding: utf-8 -*-
"""2026-12-08 10:00 例行巡检：本轮后台抓取净增 4 条，NLLB 机翻硬伤人工定稿。

修复重点：XCITY 误译为「城市」、Nvidia 误译为「纳维迪亚」、
Tuya Smart 误译为「图亚智能」、AMD 误译为「高级微设备公司」、
「associated-gas」/「compute nodes」/「HVAC」等术语失真。
流程：回填 news.json + JSON 覆盖表，经 scripts/regen_overrides.py 固化为代码层，
最后调用 report.py 重生成摘要报告。
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "XCITY Plans 20GW Argentine AI Buildout Using Solar and Gas":
        "XCITY 计划利用太阳能与天然气在阿根廷建设 20GW 算力集群",
    "AMD buys robot testing startup Robotec.ai to push further into physical AI":
        "AMD 收购机器人测试初创公司 Robotec.ai，进一步加码物理 AI",
    "Nvidia, Microsoft, OpenAI and Notion form AI data interoperability consortium":
        "NVIDIA、Microsoft、OpenAI 与 Notion 成立 AI 数据互操作性联盟",
    "Tuya Smart Links Home Energy Assets to French Flexibility Platform":
        "涂鸦智能将家庭能源设备接入法国灵活性平台",
}

SUMMARY_FIX = {
    "XCITY Plans 20GW Argentine AI Buildout Using Solar and Gas":
        "XCITY 集团于 2026 年 12 月 8 日宣布，计划在阿根廷建设两个旗舰算力节点，首期总容量 20GW：在圣胡安（San Juan）配套太阳能发电，在内乌肯（Neuquén）配套伴生天然气发电。这些设施旨在运行对延迟不敏感的 AI 模型训练与推理，但圣胡安项目的公开记录显示该站点仍处于早期开发阶段，截至 2026 年 11 月 30 日尚无任何设施建成或投入运营。",
    "AMD buys robot testing startup Robotec.ai to push further into physical AI":
        "超威半导体（AMD）正加码机器人领域，于今日宣布收购总部位于波兰华沙的初创公司 Robotec.ai sp. z o.o.，交易金额未披露。该公司专注机器人仿真与测试技术，此次收购将扩展 AMD 在物理 AI（具身智能）方向的布局。",
    "Nvidia, Microsoft, OpenAI and Notion form AI data interoperability consortium":
        "微软、NVIDIA、OpenAI Group PBC 与 Notion Labs 于今日共同成立一个新的 AI 联盟。这些公司将该组织命名为「互操作上下文」（Interoperable Context）工作组，将致力于降低在 AI 智能体之间迁移上下文（即数据）的难度。",
    "Tuya Smart Links Home Energy Assets to French Flexibility Platform":
        "涂鸦智能（Tuya Smart）、Conow 与 Survoltage 于 2026 年 12 月 8 日宣布，Conow 的住宅储能系统以及接入涂鸦平台的高功率设备（包括电动汽车充电桩和暖通空调 HVAC 系统），已完成与 Survoltage 在法国的能源灵活性服务平台的技术对接。",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            it["method"] = "nllb+manual"
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("news.json 回填定稿 %d 条" % applied)

    regen = os.path.join(BASE, "scripts", "regen_overrides.py")
    if os.path.exists(regen):
        r = subprocess.run([sys.executable, regen], cwd=BASE,
                           capture_output=True, text=True)
        print("regen_overrides:", r.stdout.strip()[-300:], r.stderr.strip()[-200:])

    rp = os.path.join(BASE, "report.py")
    r = subprocess.run([sys.executable, rp], cwd=BASE,
                       capture_output=True, text=True)
    print("report.py:", r.stdout.strip()[-300:], r.stderr.strip()[-200:])


if __name__ == "__main__":
    main()
