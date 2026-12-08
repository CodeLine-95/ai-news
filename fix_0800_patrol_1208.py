"""0800 巡检质量修复：对 08:00 轮新增 4 条做人工定稿并回填覆盖表。

进程 08:06 重启跳过首轮，08:00 整点轮经 /api/refresh 补跑，
新增 4 条先以 NLLB 机翻入库；机翻在专有名词
（Instinct / Viktor / DoorDash / Rev Lebaredian）与固定搭配上误译明显，
本脚本用人工定稿覆盖，并同步写入 JSON 覆盖表与代码层 manual_overrides.py。
"""
import json
import os

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVER = os.path.join(BASE, "data", "titles_override.json")
S_OVER = os.path.join(BASE, "data", "summaries_override.json")
CODE_OVER = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "Instinct Adds DoorDash Ordering to Its Personal AI Agent": (
        "Instinct 为个人 AI 智能体接入 DoorDash 点单功能",
        "Instinct 创始人 Noah Shinn 于 2026 年 12 月 7 日宣布与 DoorDash 达成集成，用户可通过给个人 AI 智能体发短信来订购餐厅餐食、杂货与零售商品。该功能当天面向所有 Instinct 用户开放，将 DoorDash 配送与一个能从邀请、截图和群聊中整理需求的助理连接起来；设置只需一次性关联 DoorDash 账户。",
    ),
    "Instinct and DoorDash team up for agent-led deliveries": (
        "Instinct 与 DoorDash 联手，推出由智能体主导的外送服务",
        "想让 AI 帮你订一份卷饼吗？Instinct 与 DoorDash 新达成的合作，或将把外卖自动化推向全新水平。",
    ),
    "AI employee startup Viktor bags $100M in fresh funding": (
        "AI 员工初创公司 Viktor 获 1 亿美元新融资",
        "打造同名「AI 员工」的初创公司 Viktor 今日宣布，公司成立仅 10 个月便完成 1 亿美元 B 轮融资，估值达 20 亿美元。",
    ),
    "American Manufacturing Needs You, NVIDIA’s Suppliers Say": (
        "NVIDIA 供应商：美国制造业需要你的加入",
        "从许多方面看，正在展开的新工业革命仿佛仍属于遥远的未来：详尽的仿真可以在第一铲动土之前就演示如何建厂与运营；与工人并肩作业在工厂车间的机器人，正尽可能安全高效地制造从汽车到超级计算机的各种产品。但这一切仍离不开美国经济历次进步都需要的要素——熟练劳动力。NVIDIA 物理 AI 仿真副总裁 Rev Lebaredian 于 12 月 2 日（周三）在华盛顿特区 GTC 大会上主持了一场关于美国再工业化的讨论，与会者包括 NVIDIA 四家主要供应商的代表：Amkor、康宁（Corning）、美光科技（Micron Technology）与罗克韦尔自动化（Rockwell Automation）。从他们各自的角度来看，这波投资浪潮正将制造能力带回美国。",
    ),
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def patch_code_overrides(titles, summaries):
    """把本轮定稿写进代码层 manual_overrides.py 的两个字典（幂等）。"""
    with open(CODE_OVER, "r", encoding="utf-8") as f:
        txt = f.read()
    for en, (zh_t, zh_s) in FIXES.items():
        t_line = "    %s: %s,\n" % (repr(en), repr(zh_t))
        s_line = "    %s: %s,\n" % (repr(en), repr(zh_s))
        if t_line not in txt:
            anchor = "SUMMARY_OVERRIDES = {"
            idx = txt.index(anchor)
            head = txt[:idx]
            pos = head.rfind("\n}")
            txt = head[:pos] + "\n" + t_line + head[pos:] + txt[idx:]
        if s_line not in txt:
            pos = txt.rfind("\n}")
            txt = txt[:pos] + "\n" + s_line + txt[pos:]
    with open(CODE_OVER, "w", encoding="utf-8") as f:
        f.write(txt)


def main():
    data = load_json(DATA)
    titles = load_json(T_OVER)
    summaries = load_json(S_OVER)
    patched = 0
    for it in data["items"]:
        en = (it.get("title") or "").strip()
        if en not in FIXES:
            continue
        zh_t, zh_s = FIXES[en]
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["translated"] = True
        it["method"] = "nllb+manual"
        titles[en] = zh_t
        summaries[en] = zh_s
        patched += 1
    dump_json(DATA, data)
    dump_json(T_OVER, titles)
    dump_json(S_OVER, summaries)
    patch_code_overrides(titles, summaries)
    print("写盘条目:", len(data["items"]), "人工定稿:", patched, flush=True)
    report.main()
    print("报告已重生成", flush=True)


if __name__ == "__main__":
    main()
