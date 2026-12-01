# -*- coding: utf-8 -*-
"""2026-12-01 18:00 巡检第二批：定稿发布重启后补抓的 8 条 NLLB 机翻缺陷。

典型问题：GeoNeMo「地质智能」、卒中条「领导人速度研究」、
机器人条「重力起飞」、Model Risk Bench「风险模型位」等严重语义错误。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表 + 报告。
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
    "NVIDIA Advances Wireless Networks as Platforms for Physical AI": (
        "NVIDIA 推动无线网络成为物理 AI 平台",
        "无线网络本为连接设备而建，但同样的信号也能帮助设备理解物理世界。NVIDIA 今日发布的"
        "开源产品组合 Aerial Sense，可从 5G 及未来的 6G 信号中提取信息，无需专用雷达硬件"
        "即可检测、跟踪和定位物体。Aerial Sense 包含软件、开发工具、数据集和示例应用，"
        "帮助开发者构建并评估感知服务。借助包括 Neural MTI（用于检测和跟踪移动目标）在内的"
        " AI 技术，NVIDIA 估计其检测精度最高可比非加速的感知通信融合方法提升 1.4 倍。"
        "问题在于，网络能否在继续承载通信流量的同时提供这些感知能力。",
    ),
    "NVIDIA GeoNeMo Helps Developers Build Agents to Speed Geospatial Intelligence from Earth to Orbit": (
        "NVIDIA GeoNeMo 助开发者构建智能体，加速从地面到轨道的地理空间情报处理",
        "卫星数据帮助社区探测野火、监测农作物并应对灾害，但将观测转化为可执行的洞察可能需要"
        "数小时甚至数天，延误响应并可能危及生命。NVIDIA GeoNeMo 是一个新的开源工具包，"
        "帮助开发者构建地理空间基础模型和智能体，加快地面与轨道环境下的卫星数据分析。"
        "它包含智能体技能与工具、面向地理空间和雷达处理的加速库（如 NVIDIA cuGeo 和 cuRF）、"
        "参考设计，以及用于将基础模型适配到专业地理空间 AI 任务的模型调优工具。"
        "AWS 正在探索跨其云技术部署 GeoNeMo 的方案。",
    ),
    "Patients Move Closer to Better Treatments as NVIDIA and Healthcare Leaders Speed Research": (
        "NVIDIA 与医疗领域领导者加速研究，患者更快获得更好治疗",
        "NVIDIA 与美国生命科学领军企业正利用 AI 推进生物医学研究、开发潜在疗法，"
        "并将专业护理带到患者身边。这些在华盛顿特区 GTC 大会上展示的项目将生物数据、"
        "科学推理与实验室实验相连接，并把物理 AI 拓展至医疗机器人领域。在卒中治疗方面，"
        "快速获得专业护理能带来持久改变——治疗每延迟 10 分钟，医疗成本约增加 1 万美元。"
        "然而，美国有一半人口居住在距离能实施取栓术（用于去除导致最严重卒中的血栓的手术）"
        "的医院超过一小时的地方。卒中只是时间敏感型疾病的一个例子，专业护理并非总能触手可及。",
    ),
    "From Factory Floors to Farm Fields, Robots Take On the Heavy Lifting With NVIDIA Technologies": (
        "从工厂车间到农田，机器人借助 NVIDIA 技术承担繁重工作",
        "随着物理 AI 的进步以及贯穿每一层的安全设计，机器人正在拓展美国工人所能完成的任务，"
        "承担高要求工作并接管危险任务。对于构建机器人的开发者而言，NVIDIA Halos 是面向物理 AI "
        "的唯一全栈安全平台，它将 NVIDIA IGX Thor 工业级边缘 AI 平台与安全软件及系统检查相结合，"
        "以支持第三方认证，帮助开发者构建、验证并安全部署机器人。NVIDIA IGX Thor 片上系统"
        "已通过德国莱茵 TÜV 的 IEC 61508 一致性认证，为机器人企业和开发者提供了一个经过验证的"
        "平台，使其能更有信心地构建和扩展机器人解决方案。",
    ),
    "Dell adds Nvidia GPU acceleration and agent access controls to its AI Data Platform": (
        "戴尔为 AI 数据平台加入英伟达 GPU 加速与智能体访问控制",
        "戴尔科技（Dell Technologies）今日宣布其 AI 数据平台（Dell AI Data Platform）的"
        "一系列新功能，包括为数据引擎提供 GPU 加速，以及一套用于治理 AI 智能体如何访问"
        "企业数据的参考架构。该方案在英伟达 GTC 大会上发布。",
    ),
    "NVIDIA Announces Model Risk Bench to Help Identify and Mitigate Safety Risks": (
        "NVIDIA 推出 Model Risk Bench，帮助识别并缓解安全风险",
        "NVIDIA 正在推出 Model Risk Bench——一个建立在与微软联合开展的风险管理与评估工作"
        "以及更广泛生态贡献之上的套件，帮助开发者和企业评估模型风险并衡量潜在缓解措施的效果。"
        "该套件联合开放安全 AI 联盟（Open Secure AI Alliance）及生态伙伴，汇集了统一的风险定义、"
        "评估方法与针对性的后训练手段，为开发者提供从识别弱点、到衡量缓解效果的实用路径。"
        "NVIDIA 与微软共同制定了覆盖网络安全、数据保护、内容、人机交互与偏见等维度的"
        "通用风险分类法和评估指南。",
    ),
    "NVIDIA Strengthens US Quantum Leadership With Groq 3 LPX Breakthrough in Quantum Error Correction": (
        "NVIDIA 凭 Groq 3 LPX 在量子纠错上的突破，巩固美国量子领导地位",
        "NVIDIA 研究显示，使用 NVIDIA Groq 3 LPX 系统实现量子纠错的一种开创性方法，"
        "在运行构建实用量子超级计算机所需的关键纠错解码算法时，精度最高提升 5 倍，"
        "性能提升近 14 倍。LPX 最初为推理而设计，如今在量子计算解码方面取得突破。"
        "预计容错量子计算机将需要数万至数百万个物理（噪声）量子比特，"
        "而以高精度、低延迟完成使纠错成为可能的解码，一直是该行业的核心瓶颈。",
    ),
    "NVIDIA Local AI Systems Give America Private, Secure Access to Open Source Models, Agents and Operating Systems Running on Device": (
        "NVIDIA 本地 AI 系统让美国用户私密、安全地访问设备端开源模型、智能体与操作系统",
        "随着智能体开始代表用户采取行动，开源技术使用户能够掌控运行哪些模型，以及在哪里、"
        "如何运行——包括在本地硬件上——让技术进步更易获取、更经济、更安全。"
        "最新的本地 AI 硬件（包括 NVIDIA RTX Spark、DGX Spark 和 DGX Station）让企业"
        "能够安全、经济地运行开放模型，按需微调并用自有数据重新训练。OpenShell 等工具"
        "则让用户安全地部署和运行智能体。在华盛顿 GTC 大会上，NVIDIA 为这一技术栈的"
        "每一层带来新能力：OpenShell 支持智能体在严格安全控制下以沙箱方式运行；"
        "这一开放、安全的智能体运行时将登陆 Perplexity 的 Portable Computer 以及 "
        "ServiceNow 的 Arc 桌面智能体。",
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

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES",
                             {en: zh_t for en, (zh_t, _) in FIXES.items()})
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES",
                             {en: zh_s for en, (_, zh_s) in FIXES.items()})
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    import report
    report.main()

    print("[fix_1804_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
