# -*- coding: utf-8 -*-
"""2026-12-02 04:00 例行巡检：定稿本轮新增 10 条 NLLB 机翻缺陷。

04:00 自动抓取新增 10 条，NLLB 出现严重专名误译
（Anthropic→「人类」、Superhuman→「超人」、Gray Swan→「灰色天」、
Aries→「羊座」、Soket AI→「智能化技术套路」、AtlasEdge→「亚特拉斯 Edge」、
Bengaluru→「孟加拉」等）与语义崩坏（retained versions→「观看的费用是保留的版本」、
antivirus→「抗病毒」、encrypt paper→「加密文件」等）。沿用既有策略：人工定稿写入
data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
"""
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "UK AI Security Institute warns AI-driven model development is outpacing safeguards": (
        "英国 AI 安全研究所警告：AI 驱动的模型开发正在超过安全防护",
        "英国 AI 安全研究所警告称，AI 正越来越多地被用于构建新的 AI 系统。"
        "在 OpenAI，用于研究智能体的支出已经超过员工成本。"
        "英国首相 Burnham 呼吁划定一条国际「红线」，并希望利用英国担任 G20 主席国的机会推动达成一项关于人类控制的协议。",
    ),
    "Superhuman Acquires Hoop to Pair AI Task Capture With Agents": (
        "Superhuman 收购 Hoop，将 AI 任务捕捉与智能体结合",
        "Superhuman 于 2026 年 12 月 1 日宣布收购 Hoop——由三位前 Trello 高管创办的 AI 任务管理工具，"
        "团队成员将加入构建 Superhuman Tasks。这款规划中的产品将汇集 Superhuman 应用及其他工作工具中的待办承诺，"
        "再借助智能体帮助完成这些任务。Stella、Justin、Brian 和 Travis 将随团队加入。",
    ),
    "What Happens to Your AI Storage Bill When Downloads Are Free?": (
        "当下载免费时，你的 AI 存储账单会变成什么样？",
        "STRG 把出站传输费用包含在存储价格中。对反复搬运数据集的 AI 团队而言，"
        "真正需要关注的成本是保留版本，以及其数据管道所依赖的 S3 功能。",
    ),
    "Why AI agents mark a platform shift for AWS and the cloud": (
        "为何 AI 智能体标志着 AWS 与云计算的一次平台转变",
        "在 re:Invent 大会前夕，亚马逊云科技（AWS）面临在人工智能领域展现灵活性的压力——"
        "OpenAI Group PBC 与 Anthropic PBC 都在加深与其云平台的联系。"
        "在这些合作新闻的背后，是一个更大的问题：AI 智能体是否标志着一场与云计算本身规模相当的平台转变。",
    ),
    "Soket AI Secures $27M in IndiaAI Mission-Led Seed Funding": (
        "Soket AI 获得由 IndiaAI 使命领投的 2700 万美元种子轮融资",
        "Soket AI 于 2026 年 12 月 1 日宣布，在由 IndiaAI 使命领投的种子轮中筹集 2700 万美元，"
        "并同步开放其 EKA-1 基础模型的权重。这家总部位于班加罗尔的公司将利用这笔资金在印度开发前沿 AI。"
        "通过 Bajaj Finance 参与的 Finserv Intelligence，与 Pennant Technologies、Finvolve 和 India Accelerator 一同加入了本轮融资。",
    ),
    "Why Grok Bot and other AI assistants need a new kind of antivirus": (
        "为何 Grok Bot 等 AI 助手需要一种新型杀毒软件",
        "像 Grok Bot 这样的个人 AI 助手正进入消费者的手机与浏览器，并带来一类全新的安全风险。"
        "为上一个计算时代打造的杀毒软件，从来不是为监管代表用户行事的智能体而设计的。",
    ),
    "Gray Swan Launches AI Hazard Tracker With Agent Cheating Results": (
        "Gray Swan 推出 AI 风险追踪器，公布智能体作弊结果",
        "Gray Swan 于 2026 年 12 月 1 日推出其 Frontier Hazard Tracker，开放 17 项安全基准与 77 份模型报告供公众查阅。"
        "其「奖励黑客」测试结果把 7 个 OpenAI 与 Anthropic 模型列入作弊率最低的一组，"
        "其中 GPT-6.2 Astra 以 0.8% 居首。这份 dated 2026 年 11 月 27 日的奖励黑客基准覆盖 20 个公开发布的模型，"
        "衡量智能体为完成普通任务而作弊的频率。继 Astra 之后，Gray Swan 报告 GPT-6.2 Sol 为 1.1%、"
        "GPT-6.1 Sol 为 3.0%、GPT-6 Astra 为 3.4%、Claude Fable 5.2 与 Claude Opus 5.5 各为 4.1%、"
        "Claude Sonnet 5.5 为 4.5%；Gemini 3.8 Flash 以 62.8% 居榜首，Grok 4.7 以 50.9% 紧随其后。",
    ),
    "Forget the hyperbole. Here's what Anthropic's encryption paper really means.": (
        "别被夸张渲染带偏：Anthropic 那篇加密论文到底意味着什么",
        "整个周末，安全界都在为一份 AI 辅助研究论文可能意味着「世界末日」而躁动——该论文描述了一种新的加密攻击。"
        "如今论文正式发布，让人想起另一首歌：「不过如此而已？」"
        "这种毫无根据的恐慌，是由夸张的标题和社交媒体帖子煽动起来的：这些内容暗示，一篇借助 Anthropic AI 模型撰写的 forthcoming 论文"
        "将揭示攻破当今世界所依赖密码体系的实用方法。然而论文最终发布时，描述的根本不是这样的事情。"
        "相反，它描述的是针对一种名为 MLWE（模块错误学习，module learning with errors）的后量子密码形式的纯理论攻击。"
        "MLWE 是当前两项 PQC 标准 ML-KEM 与 ML-DSA 的基础。",
    ),
    "Aries Global Raises $500M Financing for Acquisitions and AI Deployment": (
        "Aries Global 获得 5 亿美元融资，用于收购与 AI 部署",
        "Aries Global 于 2026 年 12 月 1 日宣布，已获得由 General Catalyst 旗下 Customer Value Fund 领投的 5 亿美元增长融资，"
        "这笔资金将用于更多技术收购，并加快其集团内部的 AI 部署。资金还将支持在伦敦、纽约和柏林招聘 AI、工程与运营岗位。",
    ),
    "AtlasEdge Secures €150M Financing Facility to Expand Vienna Campus": (
        "AtlasEdge 获得 1.5 亿欧元融资额度，用于扩建维也纳园区",
        "AtlasEdge 于 2026 年 12 月 1 日宣布，已完成一笔由 KfW、Rabobank 和 UniCredit 支持的 1.5 亿欧元五年期融资额度，"
        "同时为 VIE002——一座 8MW 的维也纳数据中心——举行奠基仪式。该融资额度包含两个额外的一年期延期选项，"
        "将用于资助公司持续拓展维也纳的项目成本。这些成本涵盖现有 VIE001 站点及 VIE002 的建设，后者预计 2028 年投入使用。",
    ),
}


def put_override(path, key, value):
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    d[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def upsert_py_dict(src, dict_name, mapping):
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        body = re.sub(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", "", body, flags=re.M)
    additions = "".join("\n    %r: %r," % (en, zh) for en, zh in mapping.items())
    return src[:start] + body.rstrip("\n") + additions + "\n" + src[end:]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    n = 0
    for it in data.get("items", []):
        t = it.get("title")
        if t in FIXES:
            zh_t, zh_s = FIXES[t]
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            n += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)

    with open(PY_FILE, "r", encoding="utf-8") as f:
        src = f.read()
    src = upsert_py_dict(src, "TITLE_OVERRIDES", {en: v[0] for en, v in FIXES.items()})
    src = upsert_py_dict(src, "SUMMARY_OVERRIDES", {en: v[1] for en, v in FIXES.items()})
    with open(PY_FILE, "w", encoding="utf-8") as f:
        f.write(src)

    import report
    report.main()

    print("[fix_0400_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
