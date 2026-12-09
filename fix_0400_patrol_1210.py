# -*- coding: utf-8 -*-
"""04:00 例行巡检：定稿本轮新增条目的 NLLB 机翻硬伤。

本轮 04:00 整点抓取新增 6 条，存在专名误译（Anyscale/Rivian/Siri/Exa/
Perimeter/Menlo/Tom Gruber）、数字错译（$500M→500 亿、$7B→7 亿）与
标题截断。人工定稿后写回三层覆盖表（JSON + news.json），随后由
scripts/regen_overrides.py 固化到代码层 manual_overrides.py。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
DATA_FILE = os.path.join(BASE, "data", "news.json")

FINAL = {
    "Rivian Plans Claude Integration and Previews New Vehicle AI Features": {
        "title": "Rivian 计划集成 Claude，预览全新车载 AI 功能",
        "summary": "Rivian 计划将 Anthropic 的 Claude 集成到 Rivian Assistant 中，把车载系统从车辆控制扩展到由语音处理的工作、购物和个人任务。该公司于 2026 年 12 月 9 日在第二届 Autonomy & AI Day 上宣布该计划，并进行了早期演示，而非正式上线；现场预览的其他 Assistant 升级计划于 2027 年推出，部分会在年初落地。",
    },
    "Exa Raises $500M Series D at $7B Valuation to Move Beyond Web Search": {
        "title": "Exa 完成 5 亿美元 D 轮融资，估值 70 亿美元，拓展网页搜索之外的业务",
        "summary": "AI 搜索公司 Exa 宣布完成由 Menlo Ventures 领投的 5 亿美元 D 轮融资，估值达 70 亿美元。2026 年 12 月 9 日的这笔融资将用于推动公司超越网页搜索，打造面向 AI 智能体、覆盖公开与专有数据的更广泛信息引擎。Menlo Ventures 在投资公告中表示，Exa 过去三年每年增长超过十倍，近期年度经常性收入已突破 1 亿美元。",
    },
    "Perimeter Compute Raises $41M Seed to Deploy AI Inference Hubs": {
        "title": "Perimeter Compute 完成 4100 万美元种子轮融资，部署 AI 推理枢纽",
        "summary": "Perimeter Compute 融资 4100 万美元，计划将 AI 推理硬件部署到现有商业楼宇内，利用其富余的电力与制冷能力，而非新建数据中心。公司 2026 年 12 月 9 日的公告称，Prelude Ventures 领投了这轮超额认购的种子轮融资，将加快在美国主要城市及国际大都市的部署。",
    },
    "UK CMA Probes Meta’s WhatsApp Restrictions on Rival AI Agents": {
        "title": "英国 CMA 调查 Meta 在 WhatsApp 上限制竞争对手 AI 智能体的行为",
        "summary": "英国竞争与市场管理局（CMA）于 2026 年 12 月 9 日启动调查，核查 Meta 是否通过在 WhatsApp 上限制竞争对手的 AI 助理与智能体来滥用市场主导地位。监管机构还在考虑采取紧急临时措施，以在调查期间维持竞品智能体的可用性，不过这些措施目前仍只是提议，尚未实施。",
    },
    "The Guy Behind Siri Wants to Make Online Shopping Less Scammy": {
        "title": "Siri 幕后推手想让在线购物不再充满骗局",
        "summary": "这个假期季，Meta 的 Muse、OpenAI 的 Dots 等 AI 智能体疯狂购物。Tom Gruber 希望确保它们的行为符合我们的最佳利益。",
    },
    "Nscale Replaces Anyscale Takeover with Inference Partnership": {
        "title": "Nscale 终止收购 Anyscale，改为建立推理合作伙伴关系",
        "summary": "Nscale 与 Anyscale 已共同终止原定的收购计划，转而以战略合作伙伴关系取而代之，两家公司均保持独立。在 2026 年 12 月 9 日的公告中，Nscale 表示双方将通过 OpenRouter 提供由 Nscale 基础设施驱动的、Anyscale 构建的推理服务，现有客户合同与支持安排不变。这一决定推翻了 Nscale 于 2026 年 7 月 28 日达成、并于 7 月 30 日对外宣布的交易。",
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
        print("[fix_0400_1210] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    for it in data["items"]:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_0400_1210] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
