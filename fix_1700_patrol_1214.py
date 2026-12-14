# -*- coding: utf-8 -*-
"""17:00 例行巡检定点人工定稿：本轮新增 7 条 Unite.AI 资讯的 NLLB 直译硬伤修复。

沙箱在 14:05~17:00 休眠，平台于 17:00 恢复服务，调度器启动首轮补抓 7 条。
全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：基于英文原文重写
标题与摘要，写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。

硬伤清单：
- Black Box：$500 million 误译成「50000 亿美元」；公司名译成「黑盒」
- Gain：公司名译成「收益」；minority investment 译成「少数民族投资」
- Fylgia：pilot 译成「飞行员」；firmwide rollout 译成「公司 Harvey Rollout」
- DNP/ATOM：语序崩坏「对于日本人形机器人开发的 DNP 和 ATOM 签署」
- Constl：secured 译成「确保」；AI-ready 译成「AI 准备」
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Advokatfirman Fylgia Plans Firmwide Harvey Rollout After Pilot": {
        "title_zh": "律所 Advokatfirman Fylgia 试点后拟在全所推广 Harvey",
        "summary_zh": "斯德哥尔摩商业律所 Advokatfirman Fylgia 正将其全体律师与业务支持人员迁至 Harvey 的法律 AI 平台，全面过渡计划于 2027 年 1 月完成。Harvey 于 2026 年 12 月 14 日宣布此次扩张，此前 Fylgia 已开始使用该平台处理法律事务。该决定源于一次结构化评估：Fylgia 在真实案件中将 Harvey 与其原有法律 AI 工具进行对照测试。",
    },
    "SERES Launches AIROB to Extend Vehicle Engineering Into Physical AI": {
        "title_zh": "赛力斯推出 AIROB，将汽车工程延伸至物理 AI",
        "summary_zh": "赛力斯（SERES）于 2026 年 12 月 14 日推出 AIROB，创立了一个物理 AI 品牌，将其智能汽车工程能力延伸至面向真实世界任务的机器人。公司计划于 2026 年 12 月 17 日发布首款消费级四足机器人，因此该产品属于未来发布，而非本次品牌推出的一部分。该名称结合 AI 与 robot（机器人），表达赛力斯以人工智能为核心、以机器人为物理载体的思路。",
    },
    "Black Box Secures Expanded Hyperscaler Order for US Data Center": {
        "title_zh": "Black Box 获得美国数据中心超大规模云厂商追加订单",
        "summary_zh": "该公司宣布，Black Box 已从一家未具名的全球超大规模云厂商处获得价值超过 5 亿美元的订单，用于美国一个大型数据中心基础设施项目。其中仅部分为新增业务：约 2 亿美元是将此前已计入 Black Box 在手订单的临时订单与授权转为正式订单，另有超过 3 亿美元为全新业务。",
    },
    "DNP and ATOM Sign MOU for Japanese Humanoid Robot Development": {
        "title_zh": "大日本印刷与 ATOM 签署谅解备忘录，合作开发日本人形机器人",
        "summary_zh": "大日本印刷（DNP）与人形机器人初创公司 ATOM 签署协议，将面向制造、物流、零售及商业设施联合开发日本本土人形机器人。这份 2026 年 12 月 14 日的谅解备忘录涵盖物理 AI（即感知并判断真实世界状况、通过机器人采取行动的系统），以及机器人零部件与安全领域；示范应用与商业化仍在联合研究中。",
    },
    "Constl Secures About $60M in Equity to Expand AI-Ready Networks": {
        "title_zh": "Constl 获得约 6000 万美元股权融资，扩建 AI 就绪网络",
        "summary_zh": "Constl 从 360 ONE Asset 获得约 6000 万美元股权融资，用于扩建其覆盖全印度的光纤网络，服务超大规模云厂商、数据中心运营商与云平台。这家 Space World Group 子公司在 2026 年 12 月 14 日的公告中表示，随着 AI 应用的数据密度不断提升，该笔资金将支持数字基础设施枢纽之间的高容量、低时延链路。",
    },
    "Gain Announces $150M Minority Investment to Fund AI and US Expansion": {
        "title_zh": "Gain 宣布获 1.5 亿美元少数股权投资，用于 AI 与美国扩张",
        "summary_zh": "私募市场情报公司 Gain 即将从私募股权公司 Great Hill Partners 处获得约 1.5 亿美元的战略少数股权投资，资金将用于美国扩张与 AI 开发。Gain 于 2026 年 12 月 14 日宣布该项投资，交易仍需满足惯常的交割条件。联合创始人 Nicola Ebmeyer 与 Frister Haveman 将继续以联席 CEO 身份领导公司，并保留重要股东地位。",
    },
    "SK Telecom to Launch A.ll AI Agent With Phone and Text Access": {
        "title_zh": "SK 电讯将推出 A.ll AI 智能体，支持电话与短信接入",
        "summary_zh": "SK 电讯将于 2026 年 12 月 15 日通过普通电话与短信提供其 A.ll AI 智能体，用户无需安装应用或注册即可提问。该运营商于 2026 年 12 月 14 日宣布此项服务，电话接入不受用户所属移动运营商限制，同一 AI 也通过移动应用与 PC 网页端提供。A.ll 是该运营商 A. 的改版升级。",
    },
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def main():
    news = load(NEWS)
    tov = load(TITLE_OV)
    sov = load(SUMMARY_OV)
    items = news["items"] if isinstance(news, dict) else news

    hit = 0
    for it in items:
        en = it.get("title", "")
        if en in POLISH:
            it["title_zh"] = POLISH[en]["title_zh"]
            it["summary_zh"] = POLISH[en]["summary_zh"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for en, v in POLISH.items():
        tov[en] = v["title_zh"]
        sov[en] = v["summary_zh"]

    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print(f"人工定稿回填完成：{hit} 条资讯，{len(POLISH)} 条覆盖表")
    for en, v in POLISH.items():
        print("  -", v["title_zh"])


if __name__ == "__main__":
    main()
