# -*- coding: utf-8 -*-
"""2026-12-09 11:00 例行巡检：人工定稿本轮新增的 2 条资讯。

NLLB 把 "welding" 误译为「接」、把 "Suzuyo" 误译为「苏苏约」、
把 "expressway" 直译为「快速公路」，逐条核对英文原文后定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Samsung Deploys AI RAN Systems for Industrial Robots in Korea": {
        "title": "三星在韩国为工业机器人部署 AI RAN 系统",
        "summary": "三星电子已在韩国一家造船厂和石化工厂与 KT、SK Telecom 联合部署 AI RAN 系统，完成现场测试，并于 2026 年 11 月实现与现场机器人的端到端集成。2026 年 12 月 9 日的公告标志着这些项目从供应商遴选阶段迈入实体 AI 的工业实测：机器人通过融合 5G 连接与本地 AI 处理的网络执行焊接和安全任务。",
    },
    "TIER IV Plans Level 2 Autonomous Truck Trials for Port Logistics": {
        "title": "TIER IV 计划开展 L2 级自动驾驶卡车试验，服务港口物流",
        "summary": "TIER IV 于 2026 年 12 月 9 日宣布，正与 Suzuyo（铃与）及 Suzuyo Auto Transportation 合作开发连接日本港口与内陆物流枢纽的自动驾驶干线运输基础设施。高速公路路段计划先以 L2 级示范驾驶形式运行，而非无人驾驶商业服务；将在 2027 年 1 月和 2 月使用集装箱半挂车在东名高速公路的部分路段开展试验。",
    },
}


def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_1100_1209] 更新覆盖表:", os.path.basename(path), "改动", changed)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    hit = 0
    for it in data.get("items", []):
        vals = FINAL.get(it.get("title"))
        if not vals:
            continue
        it["title_zh"] = vals["title"]
        it["summary_zh"] = vals["summary"]
        it["translated"] = True
        it["method"] = "manual_patrol_1100_1209"
        hit += 1
        print("[fix_1100_1209] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1100_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
