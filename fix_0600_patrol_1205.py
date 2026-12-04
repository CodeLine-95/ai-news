# -*- coding: utf-8 -*-
"""06:00 例行巡检：人工定稿本轮 3 条 NLLB 机翻硬伤。

本轮典型问题（均为 NLLB-200 对法律/专名的系统性误译）：
- "Second Circuit Clears Amended DMCA Claim Against OpenAI to Proceed"
  被译成「第二巡回裁决，修改了 DMCA 对 OpenAI 的诉讼」——
  漏译 clears...to proceed（准许继续审理），且摘要把
  "vacated the dismissal"（撤销驳回）误译成「驳回了诉讼」，语义完全相反。
- "Agentic coding outruns the processes meant to govern it" 摘要机翻语句不通。
- "Apollo Research exec" 专名被音译为「阿波罗研究公司的执行官」。

人工定稿后同步写入 data/news.json 与两份 JSON 覆盖表，再由
scripts/regen_overrides.py 固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0600patrol1205"

FIX = {
    "Second Circuit Clears Amended DMCA Claim Against OpenAI to Proceed": (
        "第二巡回上诉法院准许对 OpenAI 的 DMCA 修订指控继续审理",
        "美国第二巡回上诉法院于 2026 年 12 月 4 日撤销了一审对 Raw Story Media 与 AlterNet Media 起诉 OpenAI 案件的驳回，并指示初审法院允许这两家出版商修改其有关 ChatGPT 训练数据的《数字千年版权法》（DMCA）指控。多数法官认为，拟议的修订起诉状合理主张了宪法第三条（Article III）的诉讼资格，即提起联邦诉讼的宪法门槛。",
    ),
    "Agentic coding outruns the processes meant to govern it": (
        "智能体编程的发展速度已超出旨在约束它的治理流程",
        "智能体编程正以机器编写的代码涌入企业开发流程，其速度快于沿用数十年的治理流程所能吸收的限度。对银行、联邦机构及其他受监管组织而言，问题正从「是否部署编码智能体」转向「控制措施应落在何处」。",
    ),
    "OpenAI is restricting its independent evaluators, Apollo Research exec says": (
        "OpenAI 正在限制其独立评估方，Apollo Research 高管称",
        "Apollo Research 高管表示，OpenAI 正在限制其独立评估方。OpenAI 在其实验室容纳独立评估方的试点项目已开始收到投诉。",
    ),
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    for p in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(p, p + ".bak." + STAMP)

    data = load(DATA)
    hits = 0
    for it in data.get("items", []):
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1
    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
