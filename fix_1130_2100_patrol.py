# -*- coding: utf-8 -*-
"""2026-11-30 21:00 例行巡检：修复本轮新增条目的 NLLB 机翻缺陷。

本轮 21:00 调度落库 2938 条（净增 2 条），4 条存在品牌误译 / 术语错译 / 摘要语病：
  #1 Greater Zurich「苏黎世大城市/边界实验室」→ 保留「大苏黎世地区」，frontier=前沿
  #2 Ace Waves「股波」→ 保留品牌 Ace Waves；「轮到规模」→「一轮融资，扩大…规模」
  #3 Reflection AI「反射 AI」→ 保留品牌；「基准对于」语病理顺；Beam/型号保留
  #4 Reflection AI「反射人工智能」、Beam「光束」→ 保留品牌/产品名

按既有巡检策略：同引擎全量重译会重复同样错误并覆盖大量既有人工定稿，
故这里只人工定稿本轮条目，并写入覆盖表（data JSON + 代码层 manual_overrides），
保证下一轮调度重跑时不被模型译文覆盖回去。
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
    "Greater Zurich: A frontier lab for physical AI": (
        "大苏黎世地区：物理 AI 的前沿实验室",
        "总部位于苏黎世的初创公司 Enact Intelligence 近日完成 3000 万美元种子前融资，"
        "由 AI 先驱 Yann LeCun、Mistral 首席执行官 Arthur Mensch 与 Hugging Face 联合创始人 Thomas Wolf 支持。"
        "他们的押注方向是让机器人拥有触觉。机器人能在瞬间认出一只玻璃杯，"
        "但要懂得如何稳稳握住又不将其捏碎，才是物理 AI 真正的挑战——这正是大苏黎世地区的用武之地。"
        "许多地区都在做机器人研究，但少有能形成完整闭环的；在大苏黎世地区，"
        "一个想法可以从大学白板走进仿真、进入精密工坊，再走向工厂或阿尔卑斯山坡，每一步都有专家在侧。"
        "这一闭环所覆盖的，远不止瑞士最大的这座城市。",
    ),
    "Ace Waves Secures $10M Round to Scale AI Agent Operations in US and UK": (
        "Ace Waves 获 1000 万美元融资，扩大美国与英国 AI 智能体业务规模",
        "2026 年 11 月 30 日，Ace Waves 宣布完成 1000 万美元融资，"
        "用于在美国和英国扩展其 AI 客服智能体业务，在增加部署能力的同时进一步投资其智能体技术。"
        "本轮融资由 3VC 与 DIG Ventures、Marketplace Capital、Inception Fund、FJ Labs、FIRSTPICK 及其他天使投资人支持。",
    ),
    "Reflection AI Open-Sources Iris Benchmark for AI Refusal Behavior": (
        "Reflection AI 开源 Iris 基准，评测 AI 的拒绝行为",
        "2026 年 11 月 30 日，Reflection AI 发布 Iris Safety Evaluations v1——"
        "一个开源基准，包含 1500 段人工撰写的英语对话，覆盖 15 类内容危害。"
        "它检验模型是否会在拒绝有害请求的同时仍回答无害请求，将「过度拒绝」纳入安全衡量。"
        "Reflection 公布的 v1 结果显示，Beam 对无害请求的遵从率为 83.05%，对有害请求的拒绝/转向率为 91.25%"
        "（「转向」指引导至更安全的替代回答）；Muse Spark Open 的有害请求拒绝/转向率略高，为 91.94%，"
        "但无害请求遵从率较低，为 78.10%；GPT-OSS-120B 则呈现相反的平衡："
        "无害请求遵从率 91.94%，有害请求拒绝或转向率 77.64%。",
    ),
    "Reflection AI releases Beam safety benchmark and safeguards, pitches NIST on open-weight standards": (
        "Reflection AI 发布 Beam 安全基准与保障措施，向 NIST 提议开放权重标准",
        "开放权重人工智能模型开发商 Reflection AI Inc. 今日发布一套开源安全基准，"
        "并为其 Beam 模型推出两项新的保障措施。Iris Cyber Probe 在模型运行时监测 AI 智能体是否被用于网络滥用，"
        "Iris Content Guard 则在生成后审查整段对话中是否含有有害内容。",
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
    """在 manual_overrides.py 的指定字典中插入/替换条目（保持字典结构）。"""
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        pat = re.compile(r"^\s*'" + re.escape(en) + r"'.*$", re.M)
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

    # 重新生成摘要报告，保持与网站数据一致
    import report
    report.main()

    print("[fix_1130_2100_patrol] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
