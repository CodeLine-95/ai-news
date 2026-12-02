# -*- coding: utf-8 -*-
"""02:00 例行巡检：人工定稿本轮新增条目的机翻硬伤并写入覆盖表。

NLLB 对专有名词存在系统性硬伤，本轮（2026-12-03 02:00 抓取）典型问题：
Starburst→星球爆发/星际爆发、Legion Health→军团卫生组织、
You.com→您的网站。com、RealSenseID→皇家 SenseID、Claris→克拉里斯、
Lutnick→卢特尼克（姓氏可保留音译但句式需理顺）、SCSP–NVIDIA→SCSPNVIDIA 等。
人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0200patrol1203"

FIX = {
    "Lutnick Agrees to Closed-Door Senate Panel Interview on Nvidia Exports": (
        "卢特尼克同意就 Nvidia 芯片出口接受参议院委员会闭门问询",
        "据 CNBC 2026 年 12 月 2 日报道，参议院银行委员会表示，商务部长霍华德·卢特尼克（Howard Lutnick）已同意于 2026 年 12 月 17 日接受一场宣誓并留取记录的闭门问询，内容涉及他及商务部在监管 Nvidia 芯片出口以及芯片可能被转移至中国方面所扮演的角色。这场闭门问询取代了卢特尼克原定出席 12 月 10 日公开听证会的安排——该听证会由委员会主席蒂姆·斯科特（Tim Scott）邀请他参加。",
    ),
    "Starburst Unveils Nitro to Cut CPU Use in AI Agent Queries": (
        "Starburst 发布 Nitro，降低 AI 智能体查询的 CPU 占用",
        "Starburst 于 2026 年 12 月 2 日发布 Nitro——一款向量化查询引擎，旨在降低 AI 智能体所用 Apache Iceberg 查询的延迟与 CPU 需求。该公司称，在标准分析基准测试中，其查询速度最高可达开源 Trino 的三倍，而 CPU 占用时间仅为其一半；私有预览计划于 2027 年初启动。",
    ),
    "Legion Health Raises $17M Series A to Pilot AI Prescription Renewals": (
        "Legion Health 完成 1700 万美元 A 轮融资，试点 AI 处方续方",
        "Legion Health 于 2026 年 12 月 2 日宣布完成由 Nava Ventures 领投的 1700 万美元 A 轮融资。这家虚拟精神科诊所正准备在犹他州开展试点，由 AI 授权续开部分精神科药物。公司计划在 2026 年底前上线。Nava Ventures 创始人兼管理合伙人 Freddie Martignetti 加入 Legion Health 董事会。",
    ),
    "Google Cuts Gemini 4 Live Voice and Translation Latency": (
        "Google 降低 Gemini 4 Live 的语音与翻译延迟",
        "Google 于 2026 年 12 月 2 日发布 Gemini 4 Live 与 Gemini 4 Live Translate，称语音交互的首个音频输出时间（time to first audio）缩短至 0.39 秒，初始翻译等待时间从三秒以上降至两秒以内。此次更新还加入可调推理强度、主动视频与更丰富的语音控制。Gemini 4 Live 旨在让语音智能体在处理更复杂请求时依然保持快速响应。",
    ),
    "AI agents in regulated industries revive the cloud trust debate": (
        "受监管行业的 AI 智能体重新引发云信任之争",
        "多年来，亚马逊云科技（AWS）一直试图说服银行、电信运营商与政府机构，把它们认为永远不会离开数据中心的工作负载迁移上云。如今人工智能正在重新开启这场辩论：受监管行业中的 AI 智能体引发了同样的信任问题。",
    ),
    "IBM sees a bigger prize in the enterprise AI race": (
        "IBM 在企业 AI 竞赛中看到更大回报",
        "限制 AI 支出看似财务上明智，却可能让企业无法获得这项技术最大的回报。随着企业重新思考其 AI 运营模式，财务负责人必须识别出能创造可衡量业务价值的投资，而非仅仅专注于控制成本。—— IBM Corp.",
    ),
    "Claris Opens FileMaker Developer Preview for Agentic AI Coding": (
        "Claris 开放 FileMaker 智能体 AI 编码开发者预览",
        "苹果旗下公司 Claris 于 2026 年 12 月 2 日开放其 FileMaker 智能体开发套件（Agentic Development Kit）早期试用。开发者可借助包括 Anthropic 的 Claude Code、Cursor 与 OpenAI 的 Codex 在内的 AI 编码环境，直接构建和修改 FileMaker 业务应用。Claris 计划于 2027 年初正式发布。该套件以独立的 FileMaker Pro 开发者预览版本形式提供。",
    ),
    "Google Cloud Brings Conversational Analytics to Bigtable and Firestore": (
        "Google Cloud 为 Bigtable 和 Firestore 引入对话式分析",
        "Google Cloud 于 2026 年 12 月 2 日开放 Bigtable 与 Firestore 的对话式分析（Conversational Analytics）公开预览，让分析师和开发人员通过自然语言查询与嵌入式数据智能体来处理运营数据。在 Bigtable Enterprise 与 Enterprise Plus 上，该服务生成 GoogleSQL；在兼容 MongoDB 的 Firestore Enterprise 上，则生成 MongoDB 查询语言（MQL）。分析师无需编写代码即可用临时问题探查运营数据。",
    ),
    "Starburst targets AI agent query bottlenecks with vectorized execution engine": (
        "Starburst 以向量化执行引擎破解 AI 智能体查询瓶颈",
        "Starburst Data Inc. 今日推出一款重新设计的查询引擎，称其运行 Apache Iceberg 查询的速度最高可达所基于的开源 Trino 的三倍，而 CPU 占用时间仅为其一半。Starburst 表示，Starburst Nitro 解决了 AI 智能体访问企业数据时日益增长的计算需求。",
    ),
    "You.com Adds People and Company Search to Its Web Search API": (
        "You.com 在其 Web 搜索 API 中加入人物与公司搜索",
        "You.com 于 2026 年 12 月 2 日推出 Knowledge Pro，引入一种 Web 搜索 API 模式，可在网页结果之外返回结构化的人物职业档案与公司记录。该公司称，该模式覆盖超过 10 亿份职业档案和超过 1 亿家公司，服务于研究公司及其管理者的智能体。",
    ),
    "SCSP–NVIDIA Task Force Issues 19 AI Workforce Recommendations": (
        "SCSP–NVIDIA 工作组发布 19 项 AI 劳动力建议",
        "SCSP–NVIDIA 人工智能与工作未来工作组于 2026 年 12 月 2 日发布最终报告《实现所有美国人的 AI 承诺》（Realizing AI's Promise for All Americans），提出 19 项建议，并敦促政府、产业界、学术界、劳工界和慈善机构设计或落实这些建议，理想情况下在 12 至 24 个月内完成。在证据尚未明朗前就采取行动的论据，基于的是不确定性，而非已记录的失业率激增。",
    ),
    "AI software factories still need human help, says Sonar CEO Tariq Shaukat": (
        "Sonar 首席执行官 Tariq Shaukat：AI 软件工厂仍需人类协助",
        "「至少在可预见的未来，人类在确保编码智能体获得正确信息与恰当上下文方面仍扮演着重要角色。」",
    ),
    "femtoAI Expands Edge AI Platform to Digilent FPGA Developers": (
        "femtoAI 将边缘 AI 平台扩展至 Digilent FPGA 开发者",
        "femtoAI 于 2026 年 12 月 2 日宣布与美国国家仪器公司（NI）合作，将其 AI 芯片与模型压缩工具引入 Digilent 基于 FPGA 的开发平台，预计超过 10 万名开发者将能使用其稀疏处理单元（Sparse Processing Unit）技术。Digilent 用户可访问 femtoAI 的开发者社区，包括压缩模型、编译器，以及用于测量、仿真与文档化的 Sparsity Studio。",
    ),
    "RealSenseID launches with $19M to develop intelligent facial authentication access solutions": (
        "RealSenseID 正式成立，获 1900 万美元开发智能面部识别门禁方案",
        "智能视觉人工智能生物识别门禁解决方案公司 RealSenseID Inc. 今日正式成立。该公司从 RealSense Inc. 分拆而来，获得最高 1900 万美元资金，用于支持产品开发与拓展商业运营。",
    ),
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    for p in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(p, p + ".bak." + STAMP)

    data = load(DATA)
    hits = 0
    for it in data.get("items", []):
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1
    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
