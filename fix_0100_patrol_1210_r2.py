# -*- coding: utf-8 -*-
"""2026-12-10 01:00 巡检第二轮：定稿服务重启后首轮补抓的 4 条机翻硬伤。

专名误译（Enclave→恩克拉夫、Octen→Octens、ekai→EKAI、Axios→埃克西奥斯）、
句式病句（Octen 标题「什么…揭示」）。写覆盖表并回写 news.json。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
MO_FILE = os.path.join(BASE, "manual_overrides.py")

FINAL = {
    "Enclave launches bot that connects cybersecurity engineers with proactive alerts and one-click solutions": {
        "title": "Enclave 推出机器人，为网络安全工程师推送主动告警与一键处置方案",
        "summary": "智能体 AI 网络安全平台 Enclave AI Inc. 今日宣布推出一款新界面，可直接向工程师发送消息，在情况发生变化或需要他们关注时提前提醒。新推出的 Enclave Bot 会将安全告警发送到工程师的 Slack 和 Microsoft Teams，让他们能在问题酿成事故之前先行处置。",
    },
    "Choosing a Search API for AI Agents: What Octen’s Benchmark Results Reveal": {
        "title": "为 AI 智能体选择搜索 API：Octen 的基准测试结果说明了什么",
        "summary": "Octen 与 Parallel 说明了为什么 AI 团队应当基于答案质量、任务耗时和总成本来比较搜索工具，而不只是看单次查询的表现。",
    },
    "Mo Aidrus, Co-Founder and CEO of ekai – Interview Series": {
        "title": "ekai 联合创始人兼 CEO Mo Aidrus 访谈",
        "summary": "Mo Aidrus 是 ekai 的联合创始人兼 CEO。他的经历横跨企业数据工程与咨询，包括在埃森哲任职二十年，并曾参与创建 Rayn Group。他联合创办 ekai，旨在帮助业务与数据团队把自身知识转化为 AI 系统可用的定义和数据产品。ekai 提供软件，用于为企业 AI 构建业务上下文与语义模型。",
    },
    "OpenAI to Provide Launch Funding for 14 New Axios Local Markets": {
        "title": "OpenAI 将为 14 个新增 Axios 本地市场提供启动资金",
        "summary": "据 Axios 2026 年 12 月 9 日报道，Axios Local 计划在 2027 年借助 OpenAI 提供的前期启动资金，扩展至美国另外 14 个市场。此次扩张预计将创造 20 多个采编岗位，并把该网络覆盖到 57 个市场，但资金仅用于启动阶段：Axios 必须在每个落地市场建立起可持续的商业模式。计划新增的市场兼具州府城市与郊区社区，包括加利福尼亚州萨克拉门托、纽约州奥尔巴尼和亚利桑那州格伦代尔。",
    },
}


def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_0100_r2] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(MO_FILE, "r", encoding="utf-8") as f:
        mo = f.read()
    add_t, add_s = [], []
    t_seg = mo.split("TITLE_OVERRIDES", 1)[-1].split("SUMMARY_OVERRIDES", 1)[0]
    s_seg = mo.split("SUMMARY_OVERRIDES", 1)[-1]
    for en, vals in FINAL.items():
        if ("'%s':" % en) not in t_seg:
            add_t.append("    %r: %r," % (en, vals["title"]))
        if ("'%s':" % en) not in s_seg:
            add_s.append("    %r: %r," % (en, vals["summary"]))
    if add_t:
        mo = mo.replace("\n}\n\nSUMMARY_OVERRIDES", "\n" + "\n".join(add_t) + "\n}\n\nSUMMARY_OVERRIDES", 1)
    if add_s:
        idx = mo.rfind("\n}")
        if idx != -1:
            mo = mo[:idx] + "\n" + "\n".join(add_s) + mo[idx:]
    with open(MO_FILE, "w", encoding="utf-8") as f:
        f.write(mo)
    print("[fix_0100_r2] manual_overrides.py 追加 title %d / summary %d" % (len(add_t), len(add_s)))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    items = data["items"] if isinstance(data, dict) and "items" in data else data
    for it in items:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_0100_r2] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
