# -*- coding: utf-8 -*-
"""22:00 例行巡检：人工定稿 6 条 NLLB 机翻硬伤。

22:00 整点调度抓取 6 条新条目（nllb 回填），但多条存在明显机翻硬伤：
- IEEE Spectrum「Claude Still Falls For Old Jailbreak Exploits」标题出现
  「斯蒂尔·弗洛斯」无限循环重复，属典型解码退化，必须定点修复；
- DoorDash 标题被动语序错乱，Banco Guayaquil 银行名被误译成「银行」泛称；
- Fabric（公司名）被译成「织品」，runaway AI 被译成「逃跑的人工智能」；
- 其余条目术语不准、语序生硬。

全量 retranslate.py 会覆盖历史人工定稿，故沿用定点定稿：
基于英文原文重写标题与摘要，写入 news.json 与两覆盖表，再同步代码层覆盖表，
最后重建报告。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2200patrol1204"

FIX = {
    "Anthropic’s Claude Still Falls For Old Jailbreak Exploits": {
        "title_zh": "Anthropic 的 Claude 仍会中招旧有越狱攻击",
        "summary_zh": (
            "上个月，我怀着敬畏与忐忑关注 Anthropic 首次公开募股的消息。"
            "敬畏是因为这是史上规模最大的 IPO，公司估值达 1.5 万亿美元；"
            "忐忑则是因为我对聊天机器人、尤其是 Claude 的安全问题心存担忧。"
            "Anthropic 一直将自己定位为负责任、重视安全的 AI 公司，"
            "然而依据我的专业经验，他们对软件安全问题的重视程度与同行并无二致："
            "几乎为零。我是一名专注 AI 模型安全与可解释性的研究者，"
            "早在 7 月便撰文介绍过自己的研究——发现了大量被称为「漏洞利用」的策略，"
            "可绕过聊天机器人内置的防护，诱使其向用户输出危险信息。"
        ),
    },
    "From chatbots to AI agents: Banco Guayaquil’s next chapter in banking": {
        "title_zh": "从聊天机器人到 AI 智能体：瓜亚基尔银行的银行业新篇章",
        "summary_zh": (
            "作为厄瓜多尔资产规模第二大的私人贷款机构，Banco Guayaquil S.A. 的使命是"
            "巩固客户关系，并推动其所在各金融业务板块的增长。"
            "据该行产品工程负责人 Franz Zambrano（图中）表示，"
            "AI 的部署将成为这一战略的关键要素。"
        ),
    },
    "DoorDash systems were hacked using ‘automated AI tools’": {
        "title_zh": "DoorDash 系统遭「自动化 AI 工具」攻击入侵",
        "summary_zh": (
            "DoorDash 披露了一起数据泄露事件：在 11 月遭受网络攻击后，"
            "用户地址与联系信息被曝光。根据 DoorDash 发布的通知，"
            "黑客利用自动化 AI 工具访问了其系统，并已直接联系信息被泄露的用户。"
            "DoorDash 表示：「受影响的用户数据各不相同，但绝大多数是联系信息，"
            "例如姓名、电子邮件地址、电话号码，以及配送地址或投递地点。」"
        ),
    },
    "Beyond Efficiency: How AI Could Enable a New Era of BioProsperity": {
        "title_zh": "超越效率：AI 如何开启「生物繁荣」新时代",
        "summary_zh": (
            "如果人工智能的下一个前沿不只是创造更多价值，"
            "而是重新思考我们所珍视之物，以及繁荣如何被创造、分享与维系，会怎样？"
            "我们关于人工智能的大多数讨论，都围绕着技术能让我们更快、更好、"
            "更大规模地做什么。但随着这些能力不断扩展，或许我们也该提出另一个问题："
            "我们正变得在哪方面更高效，目的又是什么？"
        ),
    },
    "Fabric Buys PlushCare to Pair AI with Ongoing Primary Care": {
        "title_zh": "Fabric 收购 PlushCare，将 AI 与持续初级护理相结合",
        "summary_zh": (
            "Fabric 于 2026 年 12 月 4 日宣布收购 PlushCare——"
            "一家已为超过 140 万名患者提供服务的全国性虚拟初级护理机构，"
            "由此将成熟的医生网络纳入其 AI 支持的护理业务。"
            "PlushCare 将继续以自有品牌运营。患者可自主选择医生并持续就诊，"
            "护理团队则在就诊间隙提供预防与慢病管理服务。"
        ),
    },
    "The biggest obstacle to runaway AI is paying for compute": {
        "title_zh": "失控 AI 的最大障碍：谁来为算力买单",
        "summary_zh": (
            "一个出人意料却十分现实的障碍，或许正阻止 AI 智能体不受控制地蔓延："
            "找到并支付其生存所需的算力。"
        ),
    },
}


def backup(path):
    if os.path.exists(path):
        shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            it.pop("needs_retranslate", None)
            it.pop("retranslate_attempts", None)
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；两覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
