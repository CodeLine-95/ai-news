# -*- coding: utf-8 -*-
"""2026-12-08 02:00 例行巡检：本轮后台抓取新增 8 条，NLLB 机翻硬伤人工定稿。

修复重点：BoodleBox→「布德尔盒盒」、GitHub→「基特哈布」、Crusader Kings 3→
「十字军王 3」、Paradox 论坛→「悖论论论坛」、Velox Foundation 句式不通、
On theCUBE Pod 标题截断等。流程：回填 news.json + JSON 覆盖表，经
scripts/regen_overrides.py 固化为代码层，最后调用 report.py 重生成摘要报告。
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
METHOD = "manual_patrol_0200_1208"

# 按条目 ID 定稿（key 为英文原标题，运行时从 news.json 精确读取，避免撇号差异）
FIX_BY_ID = {
    "4e3bd3dfe1a92c238bfbdd5e77ddac85": (
        "Hoid 获 780 万美元种子融资，打造 AI 推理平台",
        "Hoid 于 2026 年 12 月 7 日宣布，由 Inovo.vc 领投完成 780 万美元种子轮融资。"
        "这家 AI 基础设施初创公司计划在现有 NVIDIA 与 AMD 支持之外继续拓展，同时构建全栈推理平台。"
        "其智能体编译器旨在把原本需要数周的芯片专用模型调优缩短至数天。"
        "Triatomic Capital 与 a16z Speedrun 也参与投资，天使投资人来自 OpenAI、NVIDIA、DeepMind 与 Palantir。",
    ),
    "74a03c3ed19fdbcf161120995058a1c0": (
        "Evergent 首席 AI 与产品官 Ria Kapila 访谈",
        "Ria Kapila 是 Evergent 首席 AI 与产品官。她的职业经历涵盖微软与亚马逊的工程、产品与战略岗位，"
        "包括参与 Alexa 开发者生态与微软 AI 平台的工作。她专注于打造将企业上下文与实际业务成果相连的 AI 产品。"
        "Evergent 为媒体、电信、体育及其他数字服务领域的企业提供订阅变现与客户管理技术。",
    ),
    "52f72c98c045ac4fe41e6829094e6e08": (
        "theCUBE Pod：AWS 全面押注 AI 智能体，NVIDIA 面临越来越多审视",
        "在 AWS re:Invent 大会上，亚马逊云科技（AWS）公布了一项计划，将其整个云服务体系围绕 AI 智能体重新定位，"
        "并把安全性与可靠性作为核心优先事项。在本周对 AI 攻击的担忧推动比特币价格大幅下跌之后，最后这一点尤为关键。",
    ),
    "d1e290ef66466d8df9758240568213ee": (
        "BoodleBox 让团队跨模型共享 AI 上下文",
        "BoodleBox 的「Boxes」让新的 AI 对话可以调用跨模型的更早对话内容。代价是：同一个 Box 里的每个人都能看到其中的对话与文件。",
    ),
    "e8714b66c55e837f162e0d1a25ab3e5c": (
        "GitHub Copilot Fusion Max 以更低成本领跑编码智能体指数",
        "GitHub 于 2026 年 12 月 7 日报告称，Copilot Fusion Max 在包含 17 个智能体的 Artificial Analysis 编码智能体指数 v2.1 中拿到最高分 60 分，"
        "按 12 月 4 日的数据，平均每任务按量付费 API 成本为 4.13 美元。以最大投入运行 Claude Opus 5.5 的 Claude Code 得 58 分、每任务 12.61 美元，"
        "平均消耗 1590 万 token、耗时 66 分钟；Fusion Max 则为 770 万 token、30 分钟。"
        "该指数对 FrontierCode-AA 2.0、Terminal-Bench 4.1 与 SWE-Atlas-QnA-AA 同等加权，每项任务平均尝试三次后再对任务分数取平均。"
        "Artificial Analysis 建议将综合分与单项基准结果结合阅读，因为相近的总分可能掩盖不同优势。"
        "成本指标包含输入、输出、缓存写入及适用的折扣缓存输入费用；它不衡量订阅价格，也不计入生产部署的基础设施、工程与监管成本，并且不含 GitHub 的促销折扣。",
    ),
    "8461b52421c9509925dddb6c5da13a24": (
        "Meta 捐出 Velox 后，Linux 基金会拟成立 Velox 基金会",
        "Linux 基金会于 2026 年 12 月 7 日宣布，Meta 已将其开源数据执行引擎 Velox 捐给基金会，基金会计划为此成立专门的 Velox 基金会。"
        "该拟议中的组织将为已被 IBM、Google Cloud 与微软数据产品采用的软件提供中立治理，"
        "为依赖分析型与 AI 工作负载基础设施的公司提供共同的协作基础。",
    ),
    "dc7272d1db7cd543d9682c313689fdc7": (
        "《十字军之王 3》总监承认未披露的 AI 使用导致文案质量低劣",
        "数周以来，Paradox Interactive《十字军之王 3》的玩家一直觉得游戏近期推出的「Silk and Silver」DLC 文案有些不对劲。"
        "周五，游戏总监 Alexander Oltner 在 Paradox 论坛上承认了问题所在——他在写作过程中「使用了 AI 来辅助构思和措辞」，"
        "导致内容「不符合我们的质量标准」。Oltner 说，《十字军之王 3》的大部分内容由游戏设计团队在他的指导下撰写，"
        "并在他「最终批准」之前经过「内部审核流程」。而「Silk & Silver」DLC 则是他自己执笔（借助 AI），"
        "并且在没有「像其他人作品那样的第二双眼睛审阅」的情况下就自行签字放行。",
    ),
    "b66f239ad32c6c222ff57a3339af69c3": (
        "DoiT 联合创始人兼 CEO Vadim Solovey 访谈",
        "Vadim Solovey 是 DoiT 的联合创始人兼 CEO，自公司 2011 年成立以来一直任职于此。"
        "他的职业经历涵盖数据中心、虚拟化与云计算，在领导公司的同时仍坚持写代码。"
        "他的工作重点是把云与 AI 基础设施的技术现实同成本及由此产生的业务成果联系起来。"
        "DoiT 通过其云智能平台提供云与 AI 优化技术及工程专业知识。",
    ),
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

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)

    applied = 0
    for it in data.get("items", []):
        iid = it.get("id")
        if iid not in FIX_BY_ID:
            continue
        zh_title, zh_summary = FIX_BY_ID[iid]
        en = (it.get("title") or "").strip()
        titles[en] = zh_title
        summaries[en] = zh_summary
        it["title_zh"] = zh_title
        it["summary_zh"] = zh_summary
        it["translated"] = True
        it["method"] = METHOD
        applied += 1

    save(T_JSON, titles)
    save(S_JSON, summaries)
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
