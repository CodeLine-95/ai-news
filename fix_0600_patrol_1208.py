"""0600 巡检质量修复：补回 06:00 轮 6 条未翻译条目并用 NLLB + 人工定稿回填。

根因：本轮抓取时翻译引擎尚未就绪，6 条新资讯进入服务内存（STATE）但未写盘、
title_zh/summary_zh 为空。本脚本从 /api/news 取回全量条目写盘，
先用 NLLB 引擎做初翻，再用人工定稿覆盖品牌名/专有名词偏差，
同步写入 JSON 覆盖表并由 scripts/regen_overrides.py 固化到代码层。
"""
import json
import os
import urllib.request

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVER = os.path.join(BASE, "data", "titles_override.json")
S_OVER = os.path.join(BASE, "data", "summaries_override.json")
API = "http://127.0.0.1:8080/api/news"

FIXES = {
    "Nvidia’s secret deal with Beijing regulators helped Chinese AI labs catch up": (
        "NVIDIA 与北京监管部门的秘密协议助中国 AI 实验室迎头赶上",
        "DeepSeek 称，其在 2024 年训练前沿大语言模型时使用了受 NVIDIA 与中国政府一项秘密协议约束的技术。",
    ),
    "A web app for running live transcription through Cohere Transcribe 2": (
        "用 Cohere Transcribe 2 实现实时转录的网页应用",
        "Cohere 今晨发布新一代 Transcribe 2 语音转文字模型：全量版与「nano」版两款，均采用 Apache 2.0 许可。作者借助 Claude Opus 5.5 搭建了一个网页应用，把模型升级为支持实时转录；新模型在 Hugging Face OpenASR 排行榜上表现优异，全量模型 4.32GB，nano 版仅 933MB。作者早上在手机上读到新模型消息后，通过 Claude Code 远程控制在 MacBook Pro 上启动会话，让 Claude 安装模型并调试运行方式。经过几轮迭代——几乎全部在手机上完成，并通过 Tailscale 预览应用——最终得到一个效果很好的版本。代码见 simonw/cohere-transcribe-ui。",
    ),
    "AMD Acquires Robotec.ai to Link Robotics Simulation with Its Hardware": (
        "AMD 收购 Robotec.ai，将机器人仿真与自身硬件打通",
        "AMD 于 2026 年 12 月 7 日宣布收购总部位于华沙的机器人仿真公司 Robotec.ai。此次收购通过引入仿真技术，扩展了 AMD 的具身智能（物理 AI）布局，旨在加速在 AMD 硬件上开发和部署机器人与自主系统，并让测试环节更贴近硬件设计。",
    ),
    "Nvidia’s Confidential Mellanox Terms Draw Export-Control Scrutiny": (
        "NVIDIA 收购 Mellanox 的保密条款引发出口管制审视",
        "CBS News 率先报道，中国批准 NVIDIA 收购 Mellanox 时所附加的保密条件，与 DeepSeek 使用 InfiniBand 网络训练 V3 模型之间存在关联；该报道由 TechCrunch 于 2026 年 12 月 7 日转载。报道提出一种可能性：持续获得高速网络可能削弱了美国对 AI 芯片的限制，但并未证实存在违反出口管制的行为。",
    ),
    "AWS Brings HyperPod EKS Training and Deployment Into SageMaker Studio": (
        "AWS 将 HyperPod EKS 训练与部署能力整合进 SageMaker Studio",
        "亚马逊云科技（AWS）将基于 Amazon EKS 的 SageMaker HyperPod 集群的训练任务提交、模型部署与故障诊断整合进 SageMaker Studio。AWS 于 2026 年 12 月 7 日宣布这些工具，让数据科学家只需一个网页界面即可完成以往需要 Kubernetes 清单、kubectl 命令和独立监控控制台才能完成的工作。Studio 是 AWS 基于网页的机器学习开发环境。",
    ),
    "Reflection AI Completes Pretraining for 839B-Parameter Beam 2": (
        "Reflection AI 完成 8390 亿参数模型 Beam 2 的预训练",
        "Reflection AI 于 2026 年 12 月 8 日宣布完成 Beam 2 预训练。Beam 2 Base 采用稀疏混合专家架构，总参数 8390 亿、激活参数 390 亿，中途训练与后训练仍在进行。该模型在 32K 上下文长度下使用 30.7 万亿 token 预训练。Reflection 称其整体验证损失为 0.3823 bits/byte，优于 Beam Base 的 0.3990，计算效率达到上一代的 2.03 倍。",
    ),
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    # 1) 从运行中的服务取回 STATE 全量（含 6 条未写盘的新条目）
    with urllib.request.urlopen(API, timeout=60) as r:
        payload = json.load(r)
    data = {"items": payload["items"]}
    for key in ("last_update", "next_update", "total_fetched", "source_health"):
        if key in payload:
            data[key] = payload[key]
    titles = load_json(T_OVER)
    summaries = load_json(S_OVER)

    # 2) NLLB 初翻（引擎就绪则执行；失败不影响下面的人工定稿）
    targets = [it for it in data["items"] if (it.get("title") or "").strip() in FIXES]
    method = "manual"
    try:
        import translate
        zh_titles, m1 = translate.translate_list([it["title"] for it in targets], beams=2)
        zh_sums, m2 = translate.translate_list_chunked(
            [it.get("summary") or "" for it in targets], beams=3
        )
        for it, t, s in zip(targets, zh_titles, zh_sums):
            it["_nllb_title"] = t
            it["_nllb_summary"] = s
        method = "nllb+manual" if m1 != "none" or m2 != "none" else "manual"
        print("NLLB 初翻完成，引擎:", m1, m2, flush=True)
    except Exception as e:  # noqa
        print("NLLB 初翻跳过:", e, flush=True)

    # 3) 人工定稿覆盖（品牌名 / 专有名词 / 数字精度）
    patched = 0
    for it in data["items"]:
        en = (it.get("title") or "").strip()
        if en not in FIXES:
            continue
        zh_t, zh_s = FIXES[en]
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["translated"] = True
        it["method"] = method
        it.pop("_nllb_title", None)
        it.pop("_nllb_summary", None)
        titles[en] = zh_t
        summaries[en] = zh_s
        patched += 1

    dump_json(DATA, data)
    dump_json(T_OVER, titles)
    dump_json(S_OVER, summaries)
    print("写盘条目:", len(data["items"]), "人工定稿:", patched, flush=True)

    # 4) 重新生成摘要报告
    report.main()
    print("报告已重生成", flush=True)


if __name__ == "__main__":
    main()
