# -*- coding: utf-8 -*-
"""2026-12-01 07:00 例行巡检：定稿 07:00 整点抓取新增的机翻硬伤。

问题包括：品牌误译（Valve→门、Cisco→西斯科、MARA→马拉、Anthropic→人类）、
专有名词硬伤（AI slop→人工智能倾斜、Next Fest→下一次聚会、Long Ridge→长收购、
wheeled robots→轮胎机器人、Ohio→俄俄州）、句读错乱（引号错位、. . 断句）等。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，
并重新生成摘要报告，使报告与网站数据一致。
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
    "Valve Cancels February Steam Next Fest to Rework Reviews and Discovery": (
        "Valve 取消 2 月 Steam Next Fest，重做评测与游戏发现机制",
        "Valve 于 2026 年 11 月 30 日宣布取消原定于 2027 年 2 月举办的 Steam Next Fest，理由是评测审核延迟、开发者入驻流程变长，以及活动规模增长带来的压力。公司计划在改善投稿提交与游戏发现机制后，于 2027 年 6 月举办下一届展会。Next Fest 旨在帮助玩家发现即将推出的游戏，并帮助开发者在发售前积累受众。",
    ),
    "U.S. Agencies Warn Chinese Decrees Raise Semiconductor IP Risks": (
        "美国机构警告：中国法令加剧半导体知识产权风险",
        "美国国务院、国土安全部及美国贸易代表办公室于 2026 年 11 月 30 日发布联合警示，称中国国务院已生效的六项法令可能惩罚企业遵守美国法律的行为，并削弱对外国半导体设计的知识产权保护。",
    ),
    "Cisco launches Splunk SecOps on AWS with AI agents that work alongside human analysts": (
        "思科在 AWS 上推出 Splunk SecOps，AI 智能体与人类分析师协同工作",
        "网络与安全巨头思科（Cisco Systems Inc.）今日宣布推出 Splunk SecOps on AWS——与亚马逊云科技（AWS）联合开发的安全运营服务，让 AI 智能体与人类分析师并肩工作。该方案面向各种规模的组织，帮助它们在现有 AWS 环境中获得企业级防御能力。",
    ),
    "February's Steam Next Fest is canceled as Valve is swamped by AI slop": (
        "AI 垃圾内容泛滥，Valve 取消 2 月 Steam Next Fest",
        "Valve 取消了原定于 2027 年 2 月举行的 Steam Next Fest 游戏试玩展会，理由是「近期在 Steam 上发行的游戏数量大幅增加」，以及由此给 Valve 传统审核流程带来的延迟。近几周，许多独立开发者抱怨 Valve 常规的 Steam 审核流程——本应耗时「3 至 5 个工作日」——在部分情况下因积压而延长至数周。Valve 今日指出，在 Next Fest 活动前后几天，这一问题会进一步恶化，因为「大量试玩版赶在活动前提交审核」。对于刚进入 Steam 的开发者而言尤其如此，他们「完成入驻流程的等待时间比平常更长」，Valve 写道。",
    ),
    "MARA Closes Long Ridge Acquisition to Advance AI Campus Plans": (
        "MARA 完成 Long Ridge 收购，推进 AI 园区建设计划",
        "MARA Holdings 于 2026 年 11 月 30 日宣布，已以约 15 亿美元的基础收购价从 FTAI Infrastructure 手中完成对 Long Ridge Energy & Power 的收购，新增一座位于俄亥俄州、装机容量 505 兆瓦的天然气电厂及可用于建设 AI 园区的土地。MARA 提交的 8-K 表格显示，交易的法律交割日为 2026 年 11 月 27 日。其子公司 MARA USA 依据 2026 年 4 月 29 日签署的协议收购了 Long Ridge 100% 股权，使该电力业务成为 MARA 的间接全资子公司。",
    ),
    "China’s new export rules may block US access to robotics hardware": (
        "中国新出口管制或阻断美国获取机器人硬件",
        "中国宣布对机器人及相关机器人硬件与软件技术实施新的出口限制，将于今年年底前生效。这些出口管制可能使外国客户更难获取中国无可比拟的机器人供应链，尽管特斯拉等美国科技公司仍在很大程度上依赖中国制造的机器人零部件。在 11 月 30 日的声明中，中国商务部以国家安全利益为由，将出口管制范围扩大至「两用物项」，例如不带电池、重量超过 143 磅（65 公斤）的足式机器人和轮式机器人，或具备「无线电或卫星通信能力」等其他特征、并能在极端冷热条件下运行的机器人。新规同样适用于具备特定速度、续航、跳跃和攀爬性能的机器人。",
    ),
    "Week Progress": (
        "「一周进度」可视化工具",
        "工具：一周进度。又一个非常具体的工具：我的 Anthropic 订阅额度每周三上午 11 点重置，但 Claude Code 以百分比形式报告配额。目前我已用掉 72% 的额度，而现在是周一下午 2:30——因此我做了这个小工具，把一周的进度可视化为百分比，方便与我的 Anthropic 额度做对比。",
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

    print("[fix_0700_patrol_1201] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
