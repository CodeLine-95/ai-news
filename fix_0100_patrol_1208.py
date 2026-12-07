# -*- coding: utf-8 -*-
"""2026-12-08 01:00 例行巡检：本轮后台抓取新增 9 条，NLLB 机翻硬伤人工定稿。

修复重点：Chainalysis 误译为「连锁公司」、Color 误译为「颜色」、
Humanoid Robot Shipments 误译为「人类机器人运输通过 16,000」、
LexisNexis「莱克西斯尼克斯」音译失真、Amodei「黑手党式威胁」句式不通等。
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
    "Chainalysis Acquires Gen Labs to Strengthen Data Platform and Security":
        "Chainalysis 收购 Gen Labs，强化数据平台与安全能力",
    "LexisNexis Risk Solutions Adds AI-Agent Detection for Insurers":
        "LexisNexis Risk Solutions 为保险公司新增 AI 智能体检测能力",
    "Humanoid Robot Shipments Pass 16,000 as Service Deployments Lead Growth":
        "人形机器人出货量突破 1.6 万台，服务场景部署引领增长",
    "Apify AI Turns Web Data Requests Into Scheduled Jobs":
        "Apify AI 将网页数据请求转化为定时任务",
    "Vlad Matsiiako, Co-Founder and CEO of Infisical – Interview Series":
        "Infisical 联合创始人兼 CEO Vlad Matsiiako 访谈",
    "Amodei Says Investor Made \u2018Mafia-Style Threats\u2019 Over AI Safety Bill":
        "阿莫迪称投资者就 AI 安全法案发出「黑手党式威胁」",
    "Legal tech startup Clio launches Bench, a platform exclusively for judges":
        "法律科技初创公司 Clio 推出专为法官打造的平台 Bench",
    "Anthropic CEO Amodei says an investor used \"mafia-style threats\" to fight state safety rules":
        "Anthropic CEO 阿莫迪称一名投资者用「黑手党式威胁」施压反对州级安全法规",
    "Color Raises $12.5 Million for an AI Assistant That Acts Before You Ask":
        "Color 融资 1250 万美元，打造「未问先动」的 AI 助理",
}

SUMMARY_FIX = {
    "Chainalysis Acquires Gen Labs to Strengthen Data Platform and Security":
        "Chainalysis 于 2026 年 12 月 7 日宣布收购处于隐身阶段的区块链基础设施开发商 Gen Labs，并任命其三位联合创始人担任高级领导职务。30 多名工程与产品专家也将加入，扩充技术团队，以应对一起使用智能体技术的网络攻击。Dan Yadlin 出任首席技术官，Shemer Schwarz 出任首席产品官，Itay Malinger 出任首席战略官。",
    "LexisNexis Risk Solutions Adds AI-Agent Detection for Insurers":
        "LexisNexis Risk Solutions 于 2026 年 12 月 7 日宣布，保险公司现可将其「了解你的智能体」（KYA）情报能力加入数字身份与风险工作流，用于检测由 AI 智能体主导的活动。该功能通过 ThreatMetrix for Insurance 与 BehavioSec 提供，可将交互归类为人类、恶意机器人或 AI 智能体，为承保方在允许、复核或拒绝活动时提供又一重判断信号。",
    "Humanoid Robot Shipments Pass 16,000 as Service Deployments Lead Growth":
        "Counterpoint 统计显示，2026 年第三季度人形机器人出货量超过 1.6 万台，其中面向客户的场景贡献了增量的大部分。",
    "Apify AI Turns Web Data Requests Into Scheduled Jobs":
        "Apify 新推出的控制台助手可选择数据采集工具，在获得批准后运行，并将配置转变为可重复执行的定时任务。",
    "Vlad Matsiiako, Co-Founder and CEO of Infisical – Interview Series":
        "Vlad Matsiiako 是安全基础设施公司 Infisical 的联合创始人兼 CEO，他在开发软件时亲历凭证管理的困难后，与 Tony Dang 和 Maidul Islam 共同创办了该公司。他曾在 bunq 和 Figma 工作。在 Infisical，他致力于让密钥管理和访问控制对开发者切实可用，尤其是在 AI 智能体获得对日益敏感系统的访问权限之际。",
    "Amodei Says Investor Made \u2018Mafia-Style Threats\u2019 Over AI Safety Bill":
        "Anthropic CEO 达里奥·阿莫迪（Dario Amodei）在 2026 年 12 月 7 日的 X 帖文中表示，在 2024 年围绕加州 SB 1047 法案的争论中，一名投资者曾发出「过分的、黑手党式的威胁」，要求 Anthropic 直接反对该 AI 安全法案。他未点明这名投资者。此番披露是在回应外界批评 Anthropic 的游说行动未兑现其公开安全承诺；查理·布洛克（Charlie Bullock）2026 年 11 月 30 日的批评引发了这次回应。",
    "Legal tech startup Clio launches Bench, a platform exclusively for judges":
        "加拿大人工智能法律软件提供商 Clio 今日推出 Bench，这是一个专为法官和法院工作人员设计的新平台。该公司表示，该平台引入了一种「环境式」方法，用于准备与案件材料相关的文书工作。",
    "Anthropic CEO Amodei says an investor used \"mafia-style threats\" to fight state safety rules":
        "Anthropic CEO 达里奥·阿莫迪（Dario Amodei）写道，2024 年一名投资者发出「黑手党式」威胁，施压公司直接反对加州 SB 1047 法案。据他所述，Anthropic 仍寻求折中方案，结果既招致监管反对者的抨击，也受到 AI 安全倡导者的指责。",
    "Color Raises $12.5 Million for an AI Assistant That Acts Before You Ask":
        "Color 正向美国公众开放其语音优先的助理，并获得 NFX 与 a16z speedrun 的种子轮支持。该公司要验证的是：有用的提醒与主动操作，是否足以证明其获取日常应用权限的正当性。",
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
            it["method"] = "manual_patrol_0100_1208"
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
