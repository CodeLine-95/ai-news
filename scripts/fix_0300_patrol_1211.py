# -*- coding: utf-8 -*-
"""2026-12-11 03:00 例行巡检：定稿本轮新增资讯的 NLLB 机翻硬伤 + 修复空摘要漏译。

本轮 02:59 整点抓取新增 10 条英文资讯（均 method=nllb），逐条核对英文
原文后定稿。典型硬伤：Looker→「看器」、Governed→「统治」、Ciena Lifts
财务→「作为云收入上的预测」、Neuralese→「神经元」、rolls out→「滚出」、
Cox Automotive→「考克斯汽车公司」，以及数字/金额语义错乱（250 billion
→「2500亿」实为 2500 亿美元正确、300 billion→「300亿」实为 3000 亿）。
另修复一条覆盖表被置空导致的摘要漏译：
'Accurate, robust transcription for real-world audio'。

定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "Google Cloud Brings Governed Looker Workflows to Antigravity": {
        "title": "Google Cloud 将受治理的 Looker 工作流引入 Antigravity",
        "summary": "Google Cloud 的 Looker 插件现已在 Antigravity Marketplace 正式可用，让授权用户能够在 Antigravity 中查询受治理的业务数据、构建仪表板并维护 LookML 项目。2026 年 12 月 10 日发布的这一版本，用一次插件安装取代了本地连接器与技能文件维护（针对 Looker 托管实例）——前提是管理员启用受管工具并注册 Antigravity 以支持浏览器登录。",
    },
    "Ciena Lifts Fiscal 2027 Forecast as Cloud Revenue Climbs 74%": {
        "title": "Ciena 上调 2027 财年业绩预期，云业务收入增长 74%",
        "summary": "Ciena 在 2026 年 12 月 10 日公布的业绩中，将 2027 财年营收预期上调至 86 亿美元，上下浮动 2 亿美元；此前第四财季营收同比增长 33% 至 18 亿美元。首席执行官 Gary Smith 将客户需求归因于支撑 AI 投资所需的广域光连接，而高于预期的库存费用拖累了当季毛利率。",
    },
    "AI Coding Has Spread Beyond Engineering, but Security Controls Lag": {
        "title": "AI 编程已走出工程部门，但安全管控滞后",
        "summary": "Cycode 对 400 名美国安全负责人开展的调查发现，AI 编程工具在工程部门之外已被广泛使用，但只有不到一半的受访者表示对每一位员工的工作站都设有管控措施。",
    },
    "Jackson Study Finds Reading Gains With AI-Assisted Classroom Practice": {
        "title": "杰克逊研究发现，AI 辅助课堂练习带来阅读能力提升",
        "summary": "一项覆盖杰克逊 28 所学校的配对研究发现，使用 Coursemojo 的学生整体阅读能力有小幅提升，而拥有个性化教育计划（IEP）的学生进步更为明显。",
    },
    "Landing in America: Why AI Founders Want the US, and What to Set Up First": {
        "title": "落地美国：AI 创始人为何青睐美国，以及首先该做什么",
        "summary": "外国 AI 创始人通常问我如何在美国注册公司，但更好的首要问题是：公司需要美国做什么？因为这个答案决定了公司架构的搭建方式。流向 AI 的资金绝大多数集中在美国。据 Crunchbase 数据，2026 年第一季度美国公司筹集了约 2500 亿美元风险投资，而全球 3000 亿美元投资中，AI 占了约 2420 亿美元。",
    },
    "Gemini in Chrome Rolls Out Chat Creation and Automatic Skill Selection": {
        "title": "Chrome 中的 Gemini 推出聊天创建与自动技能选择功能",
        "summary": "Google 正在推出三项 Chrome 版 Gemini 更新，让桌面用户能够通过聊天创建技能、附加参考文件，并让 Gemini 自动应用相关的已保存技能。2026 年 12 月 10 日的公告称，此次推送覆盖 Gemini in Chrome 支持的所有地区和语言。这些更新扩展了 2026 年 4 月 14 日推出的 Chrome「技能」功能——用于保存实用的 AI 提示词并一键重新运行。",
    },
    "Google Expands Gemini’s Connected App Catalog with Seven Integrations": {
        "title": "Google 为 Gemini 连接应用目录新增七项集成",
        "summary": "Google 于 2026 年 12 月 10 日开始为 Gemini 推出七款新的连接应用（Connected Apps），让用户使用个人 Google 账户即可管理工作、搜索房源和比对处方药价格，而无需在多个服务间切换。Google 表示其连接应用目录现已超过 70 项集成。每项新应用均要求用户年满 18 岁，国家、语言和界面支持情况因应用而异，详见 Google 的可用性与要求表格。",
    },
    "Only AI Can Understand ‘Neuralese.’ That’s a Problem for Humans": {
        "title": "只有 AI 能懂「神经语」，这对人类是个问题",
        "summary": "随着 AI 模型变得越来越智能，只有机器才能理解的隐秘语言所带来的风险只会越来越大。",
    },
    "Cox Automotive Unveils Dealer Data Links for Claude and ChatGPT": {
        "title": "Cox Automotive 推出面向 Claude 与 ChatGPT 的经销商数据连接",
        "summary": "Cox Automotive 正通过新的模型上下文协议（MCP）连接器，把经销商数据接入 Claude 和 ChatGPT，让符合条件的经销商用户能在自己的 AI 助手中提问并批准操作。据 Cox Automotive 2026 年 12 月 10 日公告，Fullpath MCP 已向符合条件的用户开放，vAuto 处于邀请制测试阶段，Autotrader 的邀请制测试计划于 12 月晚些时候推出。测试期间功能可能发生变化。",
    },
    "Gemini in Chrome can now automatically apply saved AI skills": {
        "title": "Chrome 中的 Gemini 现可自动应用已保存的 AI 技能",
        "summary": "现在你可以让 Chrome 自动应用技能、与 Gemini 聊天创建技能，并在指令旁附加参考文件。",
    },
    # 修复覆盖表被置空导致的摘要漏译（02:00 新增条目）
    "Accurate, robust transcription for real-world audio": {
        "title": "面向真实世界音频的精准、稳健转录",
        "summary": "Google 发布 Gemini Transcribe 1 与 Live 1，提供高精度流式转录、最长 8 小时的批量音频处理以及自定义偏置功能。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))


if __name__ == "__main__":
    main()
