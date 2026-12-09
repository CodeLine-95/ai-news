# -*- coding: utf-8 -*-
"""2026-12-09 14:00 例行巡检：人工定稿本轮整点抓取新增的 4 条资讯。

NLLB 对专有名词与常见术语的机翻存在明显误译：
  - ships 误译为「船舶」（实为动词「出货/发货」）
  - humanoids 误译为「人类化物」（应为「人形机器人」）
  - presented 误译为「上演」（应为「报告/发表」）
  - ingestible health monitors 语义崩坏为「食健康监测器」
  - Geekplus 未还原中文名「极智嘉」，Lunate's 误为「Lunates」
逐条人工核对英文原文后定稿标题与摘要，回写 news.json + JSON 覆盖表，
再由 scripts/regen_overrides.py 同步到代码层 manual_overrides.py，
确保本地与线上（持久卷 data/）一致。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Abu Dhabi Securities Exchange Lists Humanoid Robotics ETF": {
        "title": "阿布扎比证券交易所上市人形机器人 ETF",
        "summary": "阿布扎比证券交易所的投资者如今可通过一只以阿联酋迪拉姆（AED）交易的基金，投资人形机器人供应链上的 41 家公司，而无需逐一挑选机器人个股。该交易所 2026 年 12 月 8 日的公告确认，Lunate 旗下的 Boreas VettaFi 人形机器人 UCITS ETF 已上市，年度总费用率为 0.49%。",
    },
    "MIT’s Network of Theseus Converts AI Models for Efficient Deployment": {
        "title": "MIT 的「忒修斯网络」转换 AI 模型以实现高效部署",
        "summary": "MIT 及合作机构的研究人员开发出一种方法，可将神经网络转换为另一种架构以供部署，把用于优化的设计与最终处理数据的设计分离开来。MIT News 于 2026 年 12 月 9 日介绍了这一名为「忒修斯网络」（Network of Theseus，NoT）的方法，该方法将在神经信息处理系统大会（NeurIPS 2026）上报告。",
    },
    "Geekplus Ships Gino 1 Humanoids for Live Warehouse Validation": {
        "title": "极智嘉出货 Gino 1 人形机器人，投入真实仓库验证",
        "summary": "极智嘉（Geekplus）的 Gino 1 人形机器人已开始批量出货，将被部署到多家客户的实际运营仓库中，在真实运营场景下接受验证。2026 年 12 月 9 日的这份公告距 Gino 1 在世界人工智能大会上线下首秀不到五个月，标志着这款面向仓库场景的机器人超越了极智嘉所称行业内常见的单机演示阶段。",
    },
    "Designing deep-learning models that require less memory and power when deployed": {
        "title": "设计部署时更省内存与功耗的深度学习模型",
        "summary": "构建深度学习模型时，工程师往往被迫采用某些更易训练的设计，即便模型部署后效率较低或可解释性较差（即其推理过程难以被人理解）。一种由 MIT 及其他机构研究人员开发的全新 AI 训练方法可消除这一限制，让工程师将一种深度学习模型架构迁移到另一种更适合部署或更高效的架构，同时保持原模型的性能。例如，可摄入式健康监测设备通常没有足够的算力或电池容量，在本地部署深度学习模型来分析传入的患者数据。",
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
        print("[fix_1400_1209] 更新覆盖表:", os.path.basename(path), "改动", changed)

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
        it["method"] = "manual_patrol_1400_1209"
        hit += 1
        print("[fix_1400_1209] 已回写:", it["title"][:58])
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1400_1209] 已回写数据 %d 条" % hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
