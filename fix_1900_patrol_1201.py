# -*- coding: utf-8 -*-
"""2026-12-01 19:00 例行巡检：定稿 19:00 整点抓取新增的 10 条 NLLB 机翻硬伤。

问题包括：品牌/产品名误译（cuPlasma→"速度到速度"、Aerial Sense→"空气感觉"、
Anthropic→"人类"、Tacit→"沉默"、CoreWeave→"核心"、Hugging Face→"拥抱面孔"、
Kyber Galaxy→"号码"）、术语错译（Fusion→"速度"、library→"图书馆"、
Plasma Physics→"血质物理"、two-dimensional→"两维"）以及摘要错译。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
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

# 以稳定 id 为键，避免标题中的直引号/弯引号差异导致匹配失败
FIXES_BY_ID = {
    "5da3d212c140310a6b9870191aa0e994": (
        "NVIDIA 推出 cuPlasma，加速聚变能源模拟",
        "2026 年 12 月 1 日，NVIDIA 推出 cuPlasma——一个用于模拟等离子体如何响应磁场与辐射的 CUDA-X 库，"
        "是其参与美国能源部“创世纪任务”（Genesis Mission）的工作之一。NVIDIA 称，在单个 GPU 上二维模拟速度最高可提升 60 倍。"
        "该库正与 Pacific Fusion、Inertia Enterprises、劳伦斯利弗莫尔国家实验室、萨凡纳河国家实验室和普林斯顿等离子体物理实验室联合开发。",
    ),
    "95a4ba3064f0dcf2967dbb88023cfff0": (
        "NVIDIA 推出 Aerial Sense，为无线网络带来 AI 感知能力",
        "NVIDIA 于 2026 年 12 月 1 日发布 Aerial Sense——一个开源产品组合，可从 5G 及未来的 6G 信号中提取信息，"
        "无需专用雷达硬件即可检测、跟踪和定位物体。开发者可使用其软件、开发工具、数据集和示例应用构建并评估感知服务。"
        "借助包括 Neural MTI（用于检测和跟踪移动目标）在内的 AI 技术，NVIDIA 估计其检测精度最高可比感知与通信相结合的非加速方法提升 1.4 倍。",
    ),
    "ae16d43030ab3469a30461880800aa1a": (
        "OpenAI 警告：Anthropic 模型发现理论弱点，AI 加密突破或“熔化”互联网",
        "Anthropic 尚未发布的 Claude 模型攻克了一个支撑格密码学、已有 14 年历史的数学难题；格密码学被认为可抵御未来量子计算机的攻击。"
        "该攻击目前尚不具备实用性，但 OpenAI 研究负责人 Mark Chen 已于 11 月要求员工停止将 AI 用于密码学问题，并警告称突破可能“熔化互联网”。",
    ),
    "d1b9413ee7db9dbec3b9c38521aea189": (
        "NVIDIA 与 SpaceX 联合设计 Kyber Galaxy，打造轨道 AI 数据中心",
        "NVIDIA 于 2026 年 12 月 1 日在华盛顿特区 GTC 大会上宣布全栈太空计算平台，其 Kyber Galaxy 基础设施与 SpaceX 联合设计，面向轨道数据中心。"
        "Kyber Galaxy 利用 NVLink 将 72 块 Rubin GPU 与 36 颗 Vera CPU 连接成单一加速系统，专为推理和卫星数据处理设计。"
        "该合作旨在为太空级 NVIDIA 系统提供参考架构，供太空生态的其他合作伙伴使用。",
    ),
    "4a19ee8493c3b99ec403545adec18927": (
        "NVIDIA 预览 Nemotron 4 与 GR00T 2，扩展开放模型阵容",
        "NVIDIA 在 2026 年 12 月 1 日华盛顿特区 GTC 大会上发布面向企业智能体、机器人及其他行业的开放模型，以 Nemotron 4 和 GR00T 2 为首，"
        "并预计尚未发布的 Nemotron 4 Super 在编码、数学和多语言基准上吞吐量最高可提升 5 倍。"
        "Super 预计 2027 年初推出，随后是 Ultra 和 Lightning。该系列还包括计划于 2026 年 12 月中旬发布的 80 亿参数 Nemotron 3.5 Decision，以及 Model Risk Bench。",
    ),
    "3525699842eb4abc8ef8e2a9e7e02b89": (
        "Anthropic 的“重磅”密码学突破，其实并无大碍",
        "Anthropic 公布了一项密码学新突破，可能对抵御量子计算机攻击的数据保护算法产生潜在影响。"
        "此前数日，AI 与安全研究人员一直猜测加密领域会出现“重磅”突破；这一消息对担心通信、医疗和全球金融业底层系统面临更直接风险的人来说，多少是一种宽慰。"
        "该实验室的突破在格密码学领域——将秘密隐藏在高维网格中，持有密钥时易于导航，没有密钥时则极难求解。"
        "近年来，随着密码学向能够抵御未来量子计算机攻击的方向演进，这一领域重新受到关注。",
    ),
    "f26decc449c05e37a7dd5c004fdd4753": (
        "Tacit 发布“无声语音”耳机，用于私密 AI 输入",
        "Tacit 于 2026 年 12 月 1 日宣布结束隐身状态，推出 Founder Edition 耳机，可将刻意做出的无声口型转换为文字、合成语音或计算机命令。"
        "这家旧金山初创公司还披露累计融资 9350 万美元，并开放了该设备的预订。"
        "这款头戴式耳机旨在让用户无需出声，即可在手机或电脑上起草消息、向 AI 助手发出提示、指挥智能体和编写代码。",
    ),
    "6db9a8f7987865bf986a8bccd33de048": (
        "Qureight 选用 CoreWeave 开发 3D 胸部影像基础模型",
        "CoreWeave 于 2026 年 12 月 1 日宣布，Qureight 已选择其 AI 云平台开发用于肺部和心脏疾病研究的 3D 胸部影像基础模型。"
        "NVIDIA H100 GPU 将为这项工作提供支持，旨在加速影像生物标志物和临床试验终点的构建。"
        "两家公司在华盛顿特区 NVIDIA GTC 大会上公布了这一选择。",
    ),
    "d246dd2390e1921ddf7262dae733487c": (
        "Hugging Face 推出 Harness 适配器，为智能体运行时定制开放模型",
        "Hugging Face 发布了一套可复现的方案和开放 LoRA 适配器，可在模型实际运行的编码智能体内部，通过强化学习训练一个冻结的基础模型。",
    ),
    "6fdc08d0478f79f035792432cb8dda15": (
        "AI 在会计领域真正需要赢得信任之处",
        "会计行业正因各种模型而热议：更快的月末结账、交易分类的准确性，以及 AI 自动填写税务表单。"
        "这些都固然不错——尤其考虑到疫情以来会计师面临的倦怠——但这其实只是工作的一半。"
        "说这话的人，正是我自己——我一直在亲手打造一家 AI 原生会计公司。那么，我是不是在贬低我们如今所做的工作？绝非如此。",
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
