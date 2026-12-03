# -*- coding: utf-8 -*-
"""20:00 例行巡检：人工定稿本轮 20:00 抓取的 7 条新增条目。

NLLB 专名误译：
  - Arelion（瑞典运营商）被音译成「亚利昂」
  - Emergent（平台名）被译成「突发发发射」
  - MIIT（中国工信部）被译成「美国工商研究中心」，「humanoid」被译成「人性」
  - Zum / Zoe / Tech Mahindra / Gemini Enterprise 等品牌被音译或语序错乱
  - Looks Good to Me / Scikit-LLM 标题语义与术语不顺

定稿写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2000patrol1203"

FIX = {
    "Looks Good to Me: Why Judging AI Output Takes Knowledge of Your Own": {
        "title_zh": "「看起来不错」：为什么判断 AI 输出需要你自己的知识",
        "summary_zh": (
            "对 AI 输出的批判性思维，依赖于牢固的长期记忆联结；把事情交给生成式 AI "
            "处理，并不会建立这种联结。「顿悟式学习」（grokking）是指 AI 神经网络在远超"
            "记忆化之后继续训练，把数据压缩成一种简单模式，从而能够分析从未见过的数据；"
            "这一过程或许映照了海马体为基底神经节的直觉提炼知识的方式。"
        ),
    },
    "Arelion Adds Three European PoPs to Its AI Superhighway": {
        "title_zh": "Arelion 为「AI 超高速公路」新增三个欧洲接入点",
        "summary_zh": (
            "Arelion 于 2026 年 12 月 3 日宣布，将在里斯本、法兰克福和慕尼黑增设核心网络"
            "基础设施与接入点（PoP），扩展其「AI 超高速公路」，以连接中欧和南欧的 AI 应用、"
            "云环境与终端用户。此次扩建面向需要高容量连接至超大规模园区（hyperscale "
            "campus）的企业、新云服务商（neocloud）和批发客户。"
        ),
    },
    "Emergent Launches AI Agent to Automate Google Ads Campaigns": {
        "title_zh": "Emergent 推出 AI 智能体，自动化 Google 广告系列",
        "summary_zh": (
            "Emergent 于 2026 年 12 月 3 日推出其广告智能体，为基于其平台搭建的网站和 Web "
            "应用提供 Google 广告系列的自动化创建与管理。该智能体由 Emergent 与 Google "
            "合作开发，可让企业无需离开 Emergent，就能从已上线的网站直接开启正在投放的"
            "广告系列。它会读取网站内容、提出广告方案，并为 Google 搜索、YouTube、Gmail、"
            "Google 地图和 Discover 生成文案、图片与视频。"
        ),
    },
    "MIIT Unit Consults on Nine Proposed Mandatory Humanoid Standards": {
        "title_zh": "工信部就九项拟议强制性人形机器人国家标准公开征求意见",
        "summary_zh": (
            "2026 年 12 月 2 日，中国工业和信息化部科技司就九项拟议强制性人形机器人国家"
            "标准公开征求意见，其中包括一项规范人与机器情感互动的伦理设计标准。正式的伦理"
            "提案将限制过度的情感陪伴关系，并禁止诱导用户产生情感依赖。"
        ),
    },
    "Zum Extends Zoe AI Assistant to Families with School-Ride Controls": {
        "title_zh": "Zum 将 Zoe AI 助手扩展至家庭场景，新增校车乘车管理",
        "summary_zh": (
            "Zum 于 2026 年 12 月 2 日推出「Zoe for Families」，家长和监护人可通过 Zum "
            "家长应用获得全天候 AI 协助，查询校车信息并管理乘车。该助手基于公司的学生出行"
            "平台 Zum CMX 构建，利用实时交通数据提供巴士到站预估、时刻表、路线更新以及上车"
            "或下车细节。"
        ),
    },
    "Tech Mahindra Plans Gemini Enterprise Rollout for 50,000 Employees": {
        "title_zh": "Tech Mahindra 计划为 5 万名员工部署 Gemini Enterprise",
        "summary_zh": (
            "Tech Mahindra 与 Google Cloud 于 2026 年 12 月 3 日宣布扩大合作：Tech "
            "Mahindra 将向 5 万名员工部署 Gemini Enterprise，先在自己的运营中积累面向企业"
            "客户工作的智能体 AI 经验。此次部署将覆盖工程、企业职能与运营部门。"
        ),
    },
    "Calibrating Scikit-LLM Classifiers: Knowing When to Trust an LLM Prediction": {
        "title_zh": "校准 Scikit-LLM 分类器：何时可以信任 LLM 的预测",
        "summary_zh": "从图中不难看出 LLM 典型的过度自信问题。",
    },
}


def backup(path):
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新")
    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
