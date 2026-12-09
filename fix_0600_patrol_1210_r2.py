# -*- coding: utf-8 -*-
"""2026-12-10 06:00 巡检第二批：整点抓取新入库 11 条（05:00-05:51）机翻硬伤定稿。

硬伤类型：
1) Anthropic -> 「人类化」，Exa -> 「埃克萨」，World Mechanics -> 「世界机械公司」。
2) DealerCopilot -> 「经纪人 Copilot」，Labcorp/OnDemand 音译失真。
3) post-quantum -> 「量子后」（应为「后量子」）。
4) 病句：Nvidia 降薪句尾多余句号、Hawley 暂停法案、走私芯片句。

三层覆盖：news.json 回填 + JSON 覆盖表 + 代码层覆盖表（regen_overrides 再生），
随后 report.main() 重生报告。
"""
import json
import os
import report

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
N_JSON = os.path.join(BASE, "data", "news.json")

FIXES = [
    ("c4f64395555330928c3b1e30ddc6fc5a",
     "DealerCopilot 完成 500 万美元种子轮融资，扩展经销商 AI 服务工具",
     "DealerCopilot 于 2026 年 12 月 9 日宣布完成由 Autotech Ventures 领投的超额认购 500 万美元种子轮融资，用于扩展面向经销商服务部门的 AI 工具。资金将支持 WriteIQ 的更大规模推广——这款软件帮助服务顾问为与客户预约做好准备。预约前，顾问可通过 WriteIQ 查看客户与车辆的整合信息，包括过往维修记录。"),
    ("f9974f0c89966faa60dccdb35a2eb286",
     "NVIDIA 将首席执行官黄仁勋的薪酬降至 1 美元",
     "在周三收盘后提交的一份 8-K 公告中，公司宣布首席执行官黄仁勋的薪酬将在本财年结束前降至 1 美元。"),
    ("529f115ac505ca6202a7922ff5dff9ed",
     "IBM 与 AWS 将企业 AI 智能体计划与后量子迁移相结合",
     "IBM 与亚马逊云科技（AWS）正成立一个联合咨询与工程团队，帮助企业在向抗量子密码迁移的过程中将 AI 智能体接入核心业务系统。2026 年 12 月 9 日公布的 IBM AWS Transformation Group（IATG）整合了规划中的 IBM 认证智能体、应用现代化、受监管行业运营及密码服务。这些为拟议中的服务，而非已报告完成的客户部署。"),
    ("e82963583e23883f05dbc8e04d7be838",
     "Anthropic 在 Messages API 中全面开放异步工具",
     "在 Messages API 中使用受支持 Claude 模型的开发者，现可借助异步工具让 Claude 在长时间工具运行期间执行其他工作；Anthropic 于 2026 年 12 月 9 日宣布该功能正式可用。该功能同样适用于 Claude Managed Agents（仍处公开测试阶段），使智能体及其子智能体在工具运行时可继续工作并回复消息。"),
    ("647a587d1278c7079a223eb1b93abd5a",
     "Labcorp 将化验结果与按需检测预约接入 ChatGPT",
     "MyLabcorp 账户持有人现在可将可用的化验结果连接到 ChatGPT 的 Health 功能，无需额外支付 Labcorp 连接费用，随后即可询问近期结果或为就诊准备问题。Labcorp 于 2026 年 12 月 9 日宣布与 OpenAI 的合作，还为用户提供了从聊天机器人跳转到 Labcorp OnDemand 的路径，在那里可购买符合条件的检测项目，并在全美 2200 多个患者服务中心预约。"),
    ("c3cd1e22d17047fa856db0c398dc95b4",
     "Exa 再融资 5 亿美元，助力 AI 应用搜索网络",
     "为人工智能应用开发搜索工具的初创公司 Exa Labs Inc. 已以 70 亿美元估值完成 5 亿美元融资，由 Menlo Ventures 领投。据《财富》今日报道，TCV、Tiger Global、Evantic Capital 和 Sapphire Ventures 也参与了投资。"),
    ("fb9402ac21b8dfd079d94d4446a8d063",
     "World Mechanics 成立并获 3000 万美元融资，探究驱动机器人的 AI 内部机制",
     "这家新实验室表示将深入神经网络内部，探究生成式 AI 如何理解物理世界。"),
    ("7ce26ce5ee013e7a809ebc242dea31ed",
     "解密短信显示 Alice Huang 涉嫌参与向中国走私 NVIDIA 芯片",
     "本周，美国首次着手起诉三名被指控帮助 Megaspeed 等公司违反美国出口管制、向中国走私 NVIDIA 芯片的男子。在司法部一份新闻稿中，官员们称短信暴露了一场涉及一名 52 岁中国公民邵树伟（音，「Sam」Shao）、一名 71 岁美国公民 Yih-Shyan「Wally」Liaw 以及一名 53 岁中国台湾公民张瑞仓（音，「Steven」Chang）的数十亿美元阴谋。纽约南区联邦检察官 Jamie McDonald 向 ABC News 表示，他们的「精密诡计」依靠空壳公司和一支 100 人的队伍搭建「虚假服务器」，以向海关隐瞒发给 Megaspeed 及其他客户、最终运往中国的订单。"),
    ("f4202827adf81b19e8bca7dcfc771021",
     "霍利提议对 AI 数据中心项目实施有条件的一年期暂停",
     "根据参议员 Josh Hawley 于 2026 年 12 月 9 日提出的立法，大型 AI 数据中心的建设与升级将在法案通过后暂停一年，除非项目满足涉及居民公用事业费率、信息披露、社区意见和土地所有者补偿的要求。《AI 数据中心暂停法案》不会立即生效禁止，符合要求的项目在暂停期内可继续推进。"),
    ("bb3636459e26729709974f018646c50b",
     "OpenAI「重度用户」正在推高用水与能源消耗",
     "一份新报告揭示了单次查询的资源成本，但该公司仍未披露其整体用水或能源使用量。"),
]


def main():
    titles = json.load(open(T_JSON, encoding="utf-8"))
    summaries = json.load(open(S_JSON, encoding="utf-8"))
    news = json.load(open(N_JSON, encoding="utf-8"))
    by_id = {it["id"]: it for it in news["items"]}

    ok = 0
    for iid, zh_t, zh_s in FIXES:
        it = by_id.get(iid)
        if not it:
            print("[WARN] id 未找到:", iid)
            continue
        en = (it.get("title") or "").strip()
        titles[en] = zh_t
        summaries[en] = zh_s
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["method"] = "manual"
        it["translated"] = True
        ok += 1
        print("[FIX]", iid[:8], "->", zh_t)

    json.dump(titles, open(T_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(summaries, open(S_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(news, open(N_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("[OK] 第二批定稿 %d 条；覆盖表 标题=%d 摘要=%d；news.json=%d 条"
          % (ok, len(titles), len(summaries), len(news["items"])))

    report.main()
    print("[OK] 报告已重生成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
