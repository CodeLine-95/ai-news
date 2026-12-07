# -*- coding: utf-8 -*-
"""2026-12-07 17:00 例行巡检：本轮补跑新增3条 NLLB 机翻硬伤人工定稿。

流程：把人工定稿写入 titles_override.json / summaries_override.json（持久权威表），
再直接回填到 data/news.json 当前条目，保证数据文件与覆盖表一致。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "AI Hay Announces Gentree-Led Round as Total Funding Tops $26M":
        "AI Hay 宣布由 Gentree 领投的新一轮融资，累计融资额突破 2600 万美元",
    "Clarivate Brings Patent, Trademark and IP Litigation Data to Harvey":
        "科睿唯安将专利、商标与知识产权诉讼数据接入 Harvey",
    "AWS Relaunches Amplify as a Full-Stack Platform with Postgres and Agent-Driven Deploys":
        "AWS 重新推出 Amplify：集成 Postgres 与智能体驱动部署的全栈平台",
}

SUMMARY_FIX = {
    "AI Hay Announces Gentree-Led Round as Total Funding Tops $26M":
        "越南人工智能公司 AI Hay 于 2026 年 12 月 7 日宣布完成由 Gentree Fund 领投的新一轮融资，累计融资额突破 2600 万美元。该公告同时推出 AI Hay Platform——面向开发者、企业与公共机构提供的 API 服务，而该公司也在越南之外拓展消费级产品。",
    "Clarivate Brings Patent, Trademark and IP Litigation Data to Harvey":
        "科睿唯安（Clarivate）于 2026 年 12 月 7 日宣布，法律与知识产权专业人士现可通过 IPOne 连接器，在 Harvey 平台内直接查询其 Derwent 专利、CompuMark 商标与 Darts-ip 诉讼数据集。实际变化在于，用户可将这些数据源带入 Harvey 会话中，而不必在多个独立系统之间搬运研究成果。",
    "AWS Relaunches Amplify as a Full-Stack Platform with Postgres and Agent-Driven Deploys":
        "AWS 重新推出 Amplify，将其整合为一项服务，以固定月度价格捆绑 Web 托管、托管 PostgreSQL、身份验证以及与 PostgREST 兼容的数据 API。该平台面向开发者与编程智能体，新增按分支数据库、本地后端，以及回滚至最近 50 次部署中任一版本的能力；不过业界对其「用量触顶即暂停」的模式与锁定风险提出质疑。",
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
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("定稿并回填条目:", applied)
    print("覆盖表 titles/summaries:", len(titles), len(summaries))


if __name__ == "__main__":
    main()
