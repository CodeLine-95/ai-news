# -*- coding: utf-8 -*-
"""2026-12-08 09:00 例行巡检：本轮后台抓取新增 2 条，NLLB 机翻硬伤人工定稿。

修复重点：Saviynt 音译失真为「萨维恩特」、OpenAI endpoints 误译为「终点」、
advent calendar 误译为「冒险日历」、reasoning tokens 被「登录」等语病。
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
    "Saviynt Launches AI Agent Identity Provider with Delegation Controls":
        "Saviynt 推出带委派控制的 AI 智能体身份提供商",
    "The LLM CLI tool with reasoning, OpenAI endpoints, and integration with Datasette (Datasette Advent Day 7)":
        "LLM CLI 工具新增推理、OpenAI 端点与 Datasette 集成（Datasette 圣诞日历第 7 天）",
}

SUMMARY_FIX = {
    "Saviynt Launches AI Agent Identity Provider with Delegation Controls":
        "Saviynt 于 2026 年 12 月 7 日宣布，其 Zuma 平台内的 AI 智能体与非人类身份身份提供商 Agent Identity Authority 正式全面可用。该服务旨在记录当工作在智能体之间流转时，究竟是哪个人或系统授权了某个智能体，并在动作发生时，依据该委派权限、任务意图以及上下文策略对每一项操作进行校验。",
    "The LLM CLI tool with reasoning, OpenAI endpoints, and integration with Datasette (Datasette Advent Day 7)":
        "作者将圣诞倒计时系列的范围扩展到了 Datasette 生态中的其他项目，今天的视频聚焦 LLM 工具。他演示了今年 LLM 引入的两大特性，均来自 8 月发布的 LLM 0.32：其一是推理支持，LLM 现在可以把模型输出的推理 token 以灰色文本显示在标准错误流中，这些 token 也会被记录并可通过 Python API 获取；其二是 llm openai endpoints 命令，只需一条命令即可对任何与 OpenAI 兼容的 API 端点运行提示词。借助 uvx，用户甚至无需预先安装 LLM。",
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
            it["method"] = "nllb+manual"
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
