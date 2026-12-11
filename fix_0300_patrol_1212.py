# -*- coding: utf-8 -*-
"""2026-12-12 03:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤。

03:00 整点抓取新增 4 条英文资讯（method=nllb），逐条核对英文原文后定稿。
典型硬伤：软性国有化→「软国籍」、theCUBE→「CUBE12 月 17 日」、
dim software factories 漏译 dim、Allegheny→「艾莱根尼」、
ball bearing→「球轴承」语义崩坏等。
定稿后写三层：JSON 覆盖表 + news.json + 代码层 manual_overrides.py（由
scripts/regen_overrides.py 从 JSON 表再生成），保证线上与本地一致、重启后
不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "US Officials Discuss AI ‘Soft Nationalization’ Amid Clearance Hurdles": {
        "title": "美国官员探讨 AI「软性国有化」，安全审查成障碍",
        "summary": "据 Axios 2026 年 12 月 11 日援引业界与政府消息人士报道，美国国家安全官员与头部 AI 公司正私下讨论加强联邦政府对前沿 AI 的管控，可能包括将研究列为机密、加强监管或提高安全要求。这一被称为「软性国有化」的方案仍在讨论中，尚未出台最终政策，也未作出将 AI 研究列为机密的决定。",
    },
    "Allegheny Health Network Adds 24 Da Vinci 5 Surgical Robots": {
        "title": "Allegheny Health Network 斥资 8000 万美元增设 24 台达芬奇 5 手术机器人",
        "summary": "Allegheny Health Network（AHN）将向其机器人手术项目投入 8000 万美元，在宾夕法尼亚州西部的 8 家医院新增 24 台 Intuitive 达芬奇 5 手术机器人。该扩建计划于 2026 年 12 月 11 日宣布，将使 AHN 的达芬奇机器人机队扩充至 28 台；新系统于 2026 年 11 月交付后，预计在 2026 年 12 月前投入手术室使用。AHN 表示，此次扩建将保持其在该地区最大的达芬奇手术机器人机队规模。",
    },
    "Why dim software factories are the way forward": {
        "title": "为何「暗淡」的软件工厂才是未来方向",
        "summary": "20 世纪 80 年代，大多数汽车的制造质量都不如今日。零部件往往契合不佳，下线时仍需返工。制造商追求产量，抱持「最后再修」的心态。1992 年，雷克萨斯（丰田的豪华品牌）投放了一则广告：一颗滚珠轴承滚过车身接缝却毫无卡顿。这则广告预示了一场转变：丰田并非只是在生产线末端加强检测，而是彻底改造了整个工厂体系——从追求产量、坏了再修，转向第一次就做对、无需返工。质量并非对速度的税负，而是速度的来源。如今，软件在编码智能体方面也面临类似挑战。",
    },
    "What to expect during ‘The AI Cloud Built for Human Discovery’ event: Join theCUBE Dec. 17": {
        "title": "「为人类发现而建的 AI 云」活动看点预告：12 月 17 日加入 theCUBE",
        "summary": "随着企业走出试验阶段、直面生产级工作负载的需求，AI 云基础设施正承担起更广泛的角色。能否交付可靠、可扩展的应用，越来越取决于组织能否有效打通计算资源、数据与开发环境。这一转型被证明颇具挑战。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
