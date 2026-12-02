# -*- coding: utf-8 -*-
"""2026-12-02 21:00 例行巡检：定稿本轮新增 9 条 NLLB 机翻缺陷。

问题：专名误译（Anthropic→「人类」、GovAI→「AI」）、数字误译
（564 million→「564 万」、2028→「2026」）、语义崩坏与中英混杂。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，
防止下一轮被模型重译覆盖。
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
    "Google Deepmind's new AI maps active human genes to predict how drugs and immune signals alter cell behavior": (
        "Google DeepMind 新 AI 绘制活跃人类基因图谱，预测药物与免疫信号如何改变细胞行为",
        "Google DeepMind 发布了 Cellgemma——一个开放的 AI 模型，旨在无需开展实体实验即可预测人类细胞对特定药物的反应。"
        "该模型基于 Gemma 4 构建，在超过 5.64 亿个细胞状态上训练，可在单块 GPU 上运行，让没有大规模算力集群的学术实验室也能使用。"
        "在早期实验室测试中，研究人员用 Cellgemma 找到了一种方法，使此前对治疗产生耐药性的甲状腺癌细胞重新对现有疗法敏感。",
    ),
    "Meta puts its Muse AI agent into a $299 pocket gadget for US buyers as EU users wait beyond the UK rollout": (
        "Meta 将 Muse AI 智能体装入 299 美元口袋设备，美国用户可购，欧盟用户仍待英国首发之后",
        "Meta 于 12 月开始销售 299 美元的 Muse Charm——一款手掌大小的 AI 设备，配备 OLED 显示屏和 5G，依赖其 Muse AI 智能体运行。"
        "在评测中，它能点外卖、预约服务，但相比智能手机应用并无太多额外功能。"
        "该设备及智能体目前均未在欧盟上市。",
    ),
    "Anthropic alerted the FBI over a Claude user's bomb joke, bringing South Korean police and a tactical unit to his apartment": (
        "因 Claude 用户一句炸弹玩笑，Anthropic 通知 FBI，韩国警方与战术小队上门",
        "一名韩国 Claude 用户在聊天中威胁要炸毁 Anthropic 总部，触发 FBI 介入，警方出动战术小队响应。"
        "事后确认这只是一句在聊天里打出的糟糕玩笑。美国此前也发生过类似事件。"
        "两起事件都凸显了 AI 服务商面临的核心困境：他们必须监控数以百万计的人机对话。",
    ),
    "Amazon is building its own faster AI chips while still planning to add two million Nvidia processors by late 2028": (
        "Amazon 自研更快 AI 芯片，同时仍计划在 2028 年底前新增 200 万颗 Nvidia 处理器",
        "AWS 在 re:Invent 2026 上发布新的 Trainium3SR 推理系统，并宣布计划在 2028 年底前再增加 200 万颗 Nvidia GPU。"
        "得益于新增的 SRAM 芯片，Amazon 的 Ergo 模型预计吞吐可达每秒 2200 token。"
        "Amazon 正在把自研芯片与自研模型结合，但并未抛弃 Nvidia。",
    ),
    "Google makes it easier to find your favorite websites in Search, Discover, and AI Mode": (
        "Google 让用户在搜索、Discover 和 AI 模式中更容易找到常看的网站",
        "Google 正在推出搜索更新，让更多用户常看的网站获得曝光，并帮助发布者了解其内容在 AI 搜索功能中出现的频率。"
        "在 AI Mode 与 AI Overviews 结果中，用户偏好的来源将标注蓝色对勾徽章。"
        "其中一项变化是统一的「收藏」（Favorites）功能，可跨 Top Stories、Discover、AI Mode 和搜索 AI Overviews 查看常去网站的更多内容。"
        "该功能基于 Google 去年推出的「首选来源」（Preferred Sources），后者允许用户选择在搜索 Top Stories 中最常看到的媒体。",
    ),
    "Vistra Forms Venture to Power Texas AI Campus with Gas and Storage": (
        "Vistra 组建合资公司，以天然气与储能供电德州 AI 园区",
        "Vistra、Diamondback Energy 与 Helix Digital Infrastructure 于 2026 年 12 月 2 日宣布成立合资公司，"
        "为德州米德兰附近 Bryant Ranch 的 AI 数据中心园区建设一套 486 兆瓦的天然气与储能供电系统。"
        "首个客户是一家前沿 AI 实验室，已签署第一阶段的正式供电协议。"
        "根据一份 15 年购电协议，Vistra 将负责开发运营该系统并提供园区能源服务。"
        "合作方预计第一阶段总投资约 23 亿美元，Helix 与 Vistra、Diamondback 共同投资，并提供长期资本与数据中心专业经验。",
    ),
    "GovAI Raises $10M Series A and Launches AI Agents for Local Government": (
        "GovAI 完成 1000 万美元 A 轮融资，推出面向地方政府的 AI 智能体",
        "GovAI 于 2026 年 12 月 2 日宣布累计融资 1800 万美元，其中包括由 Inovia Capital 领投的 1000 万美元 A 轮，"
        "并推出三款面向地方政府工作的 AI 智能体。"
        "该公司称，加拿大和美国已有 200 多个地方政府使用其平台，覆盖超过 1.49 亿居民。"
        "Spider、FCVC、Garage 以及 GovAI 早期几乎所有投资方也参与了本轮 A 轮融资。",
    ),
    "How Leaders Can Use AI to Protect Time for Deep Work": (
        "领导者如何用 AI 守住深度工作的时间",
        "一个领导团队必须在周五前做出决定。AI 把会议简报的准备时间缩短了一半，省下的那一小时却被另一场会议占满。"
        "到周五下午，简报人人都已读过，最难的问题却仍悬而未决。"
        "对引入 AI 的领导者而言，真正该问的是：省下来的时间去了哪里。",
    ),
    "Build a Lightweight LLM Evaluation Harness in Python": (
        "用 Python 搭建轻量级 LLM 评测框架",
        "本文将带你用 Python 搭建一个轻量、可复用的 LLM 评测框架，结合精确匹配评分、"
        "LLM 充当裁判（LLM-as-a-judge）以及带版本管理的回归跟踪，用于捕捉提示词回归问题。",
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

    print("[fix_2100_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
