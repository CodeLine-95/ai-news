# -*- coding: utf-8 -*-
"""2026-12-01 21:00 巡检：定稿整点抓取新增 7 条中的 NLLB 机翻硬伤。

问题包括：品牌名错译（Plural→"多数"、WEKA→"韦卡"、Akamai→"阿卡马"、
Codex→"科德典"、Cenotian→"Cenotians"）、术语错译（collateral→"合并"、
60% more accuracy→"60%的准确度"、available for purchase→"购买"）。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表。
"""
import json
import os
import re

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES_BY_ID = {
    "3a8e11f66db9ed408cf2a3b69fd6451e": (
        "NVIDIA 发布 Kyber Galaxy：将 72 块 Rubin GPU 送上太阳能驱动的 SpaceX 卫星，贷款方对轨道抵押物持保留态度",
        "NVIDIA 发布 Kyber Galaxy——一款基于 Vera Rubin 架构、面向太空环境的 AI 系统，"
        "计划明年与 SpaceX 一同发射入轨。芯片厂商称，该硬件的计算密度与地面机架相当，"
        "占用空间仅为后者的三分之一。不过，贷款机构反对将被用作贷款抵押品的 AI 芯片送入轨道。",
    ),
    "aaa4e48c36083aec234ce40e915f7335": (
        "Codex 获得浏览器与桌面控制能力，可自主构建并测试 Web 应用",
        "OpenAI 的编码智能体 Codex 现在可以在 Codex 云环境中控制浏览器和桌面。",
    ),
    "3f19104c72fcc036baa71e2a8bfcb199": (
        "Plural 投资 Cenotian，支持其面向机器人部署的 AI 承保模式",
        "Plural 于 2026 年 12 月 1 日披露对 Cenotian 的投资。"
        "这家在伦敦和都柏林设有办公室的初创公司将 AI 辅助技术评估与机器人部署融资结合起来。"
        "该公司向机器制造商和系统集成商提供贷款，让工厂可在购买前试用设备，"
        "针对的是可能拖慢工业自动化项目的营运资金约束。",
    ),
    "19f40213c74f9f8f0dcd53dfff5b8919": (
        "WEKA 加入 NVIDIA 数据处理参考架构，成为存储合作伙伴",
        "WEKA 于 2026 年 12 月 1 日宣布加入 NVIDIA 数据处理参考架构，成为首批存储合作伙伴之一。"
        "早期测试中，NeuralMesh 与 WEKApod 向单台 Vera RTX PRO 服务器提供了 320 GB/s 的读取吞吐。"
        "双方将此前在 GPU 数据访问（用于训练和推理）方面的合作，进一步拓展至企业分析与智能体 AI 场景。",
    ),
    "f378591f34689cf8e39f6c071550cdbb": (
        "NVIDIA 推出经认证的 CUDA-X 技能与 Vera RTX PRO 服务器",
        "NVIDIA 于 2026 年 12 月 1 日宣布推出经认证的 CUDA-X 智能体技能，"
        "称其可帮助智能体以高出 60% 的准确率完成任务。在华盛顿特区 GTC 大会上，"
        "公司还发布了 Vera RTX PRO 服务器，介绍了基于 Groq 3 LPX 的网络安全合作，"
        "并为智能体治理贡献了新的开源成果（OpenShell）。",
    ),
    "cbdbb4d80a0c67b209426d406695d425": (
        "NVIDIA 扩大美国 AI 制造与数据中心岗位培训",
        "NVIDIA 于 2026 年 12 月 1 日在华盛顿特区 GTC 大会上宣布，"
        "公司及供应链合作伙伴计划扩大美国本土 AI 计算系统与组件的生产，"
        "目标是在美国生产价值最高达 5000 亿美元的先进计算基础设施。"
        "该公告还涵盖数据中心劳动力培训，以及与东北大学合作建设 6G 研究设施的计划。",
    ),
    "654b426a50a7bffe58c9d700e8c7763f": (
        "Akamai 推出 Agent Security，用于治理企业 AI 智能体",
        "Akamai 于 2026 年 12 月 1 日推出 Agent Security——一款独立产品，"
        "用于发现、评估和监控云平台、网关及工作负载中的 AI 智能体。"
        "公司表示，该产品将于 2027 年第一季度开售，默认不启用阻断（阻断为可选功能）。"
        "公告覆盖为运行业务工作流而构建的智能体，以及员工使用的第三方 AI 工具或智能体。",
    ),
}


def put_override(path, key, value):
    if not os.path.exists(path):
        return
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
        pat = re.compile(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", re.M)
        body = pat.sub("", body)
    additions = ""
    for en, zh in mapping.items():
        additions += "\n    %r: %r," % (en, zh)
    return src[:start] + body.rstrip("\n") + additions + "\n" + src[end:]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    title_map, summary_map, n = {}, {}, 0
    for it in data.get("items", []):
        iid = it.get("id")
        if iid in FIXES_BY_ID:
            zh_t, zh_s = FIXES_BY_ID[iid]
            en_t = it.get("title")
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            title_map[en_t] = zh_t
            summary_map[en_t] = zh_s
            n += 1

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, zh in title_map.items():
        put_override(T_JSON, en, zh)
    for en, zh in summary_map.items():
        put_override(S_JSON, en, zh)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES", title_map)
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES", summary_map)
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    print("定稿条数:", n)
    report.main()


if __name__ == "__main__":
    main()
