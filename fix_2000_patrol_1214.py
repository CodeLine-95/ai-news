# -*- coding: utf-8 -*-
"""20:00 例行巡检定点人工定稿：本轮新增 5 条资讯中 4 条 NLLB 直译硬伤修复。

20:00 整点调度抓取 5 条（19:00~19:30）。全量 retranslate.py 会覆盖历史
人工定稿，故采用定点定稿：基于英文原文重写标题与摘要，写入 news.json
与两覆盖表，再同步代码层覆盖表并重建报告。

硬伤清单：
- Wired《Is Your AI Employee Struggling?》：标题「是否在扎?」缺字（struggling）
- The Decoder《Video game traps...》：「视频游戏陷」缺字；decoys 误译为「诱惑」
- Unite.AI《Napster's Louise...》：「奢网站」缺字；member houses 误译为「成员房屋」
- Unite.AI《Who Checks What a Sponsored AI Agent...》：摘要从「11 月 10 日」开始，
  丢失开头的 ChatGPT 广告答问与 9/16 测试背景，属摘要截断

未纳入：Wired《The Jensen Huang Scandal...》——含政治敏感表述，
按既有惯例保留系统机翻原样，不做主观润色。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Is Your AI Employee Struggling? Try Saying ‘I Love You’": {
        "title_zh": "你的 AI 员工状态不佳？试着对它说「我爱你」",
        "summary_zh": "在职场中，当需要给予肯定时，AI 智能体可能比人类员工更需要鼓励的话语。",
    },
    "Video game traps can delay autonomous AI hackers, though newer models are already finding ways around them": {
        "title_zh": "电子游戏陷阱能拖延自主 AI 黑客，不过更新的模型已在设法绕过它们",
        "summary_zh": "数字类的「时间消耗」手段可以拖慢自主 AI 黑客的攻击节奏，但更强的模型已经能够绕过其中一些诱饵。",
    },
    "Napster’s Louise AI Agent Debuts on Comité Colbert’s Luxury Website": {
        "title_zh": "Napster 的 Louise AI 智能体在法国精品协会 Comité Colbert 官网亮相",
        "summary_zh": "访问 Comité Colbert 改版后网站的访客，现在可以与由 Napster 开发的实时 AI 智能体 Louise 对话，了解这家法国精品协会的会员品牌及其工艺。Napster 于 2026 年 12 月 14 日宣布上线，Louise 支持 60 种语言，并能将用户对接给协会成员以解答进一步的问题。",
    },
    "Who Checks What a Sponsored AI Agent Tells You?": {
        "title_zh": "谁来核实赞助式 AI 智能体告诉你的内容？",
        "summary_zh": "ChatGPT 中的广告现在可以回答后续提问。OpenAI 于 9 月 16 日开始与部分美国广告主测试这一名为「赞助智能体」的形式。11 月 10 日，它向更多企业开放：符合条件的美国电商与在线服务企业现在可以创建商业智能体，并将其作为自家 ChatGPT 广告的落地页进行赞助。《广告管理器指南》称，赞助版本将在未来几周陆续面向符合条件的广告主推出。广告销售也正在铺开。",
    },
    # /api/refresh 触发的抓取周期随后入库的 20:00 Ars Technica 条目：
    # 标题「人工智能食破产公司遗骸，并食员工数据」缺字且措辞生硬。
    "AI vultures devour remains of bankrupt companies and feast on employee data": {
        "title_zh": "AI「秃鹫」吞食破产公司残骸、啃食员工数据",
        "summary_zh": "当 Spirit Airlines 破产时，其员工大概没想到，自己的工作邮件、消息和人事记录会变成一项价值数百万美元的资产。但 Google 为这家航空公司的数据宝库出价 1000 万美元，希望用于训练 AI 模型。在法院即将批准出售之际才得知此事的许多员工——包括空乘、飞行员、空管员、机械师及其他运输从业者——表示反对。他们认为，出售这些记录会在未经同意的情况下暴露薪酬记录、健康信息、纪律处分记录、事故报告等机密数据。一些劳工代表警告，其影响将超出个人隐私范畴。",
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
