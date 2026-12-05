# -*- coding: utf-8 -*-
"""21:00 例行巡检质量修复：人工定稿 5 条 NLLB 机翻硬伤。

NLLB-200 系统性把专有名词 Anthropic 误译为「人类」（anthropic 词根义），
导致「Anthropic 的 IPO / 模型 / 拒绝」被译成「人类的 IPO / 人类模型 /
人类拒绝」，语义崩坏。重跑同一引擎无法修复，故写入人工覆盖表
（JSON + 代码层同步），并直接回填 news.json，避免重启前线上仍显示机翻。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

# 键为英文原标题；值为 (定稿中文标题, 定稿中文摘要)
FIXES = {
    "Liam Byrne Seeks Confidential METR Report After Anthropic Refusal": (
        "Anthropic 拒绝后，利亚姆·伯恩寻求保密的 METR 报告",
        "英国下议院商业、创新、科学与贸易委员会主席利亚姆·伯恩（Liam Byrne）于 2026 年"
        "12 月 4 日要求 Anthropic 在 12 月 11 日前以保密方式提供独立评估机构 METR 的"
        "未删节评估报告；此前该公司拒绝向议员提供该报告或其被遗漏的材料。",
    ),
    "Anthropic Model Finds 18-Year-Old Pre-Boot Firmware Flaw": (
        "Anthropic 模型发现存在 18 年的启动前固件漏洞",
        "Anthropic 在 2026 年 11 月 30 日发布的研究中表示，一个未发布的内部研究模型在 "
        "EDK II 服务器固件中发现了一个存在 18 年的关键漏洞，并协助开发了补丁。该漏洞"
        "编号为 CVE-2026-97631，可让未经认证的攻击者在机器通过网络启动、操作系统加载"
        "之前远程执行代码。这项发现发生于 2026 年 9 月初。",
    ),
    "Experts Question Anthropic’s IPO Safeguards for Public Benefit": (
        "专家质疑 Anthropic 为公共利益设立的 IPO 保障措施",
        "美联社于 2026 年 11 月 16 日报道，治理专家认为 Anthropic 计划中的首次公开募股"
        "是对其使命能否抵御盈利压力的考验；公司的公益企业结构在如何衡量社会效益方面"
        "留有相当大的自主空间。",
    ),
    'Anthropic can already retrain Mythos with "a fraction of the compute originally needed," says former researcher Coxon': (
        "前研究员科克森称：Anthropic 如今只需「原始算力的一小部分」即可重新训练 Mythos",
        "前 OpenAI 与 Anthropic 研究员雅各布·科克森（Jacob Coxon）指出，Anthropic 上市"
        "路演中的一张幻灯片是他离职的原因之一，称其表明公司的算法不仅在快速改进，而且"
        "改进速度还在加快。科克森继续呼吁暂停前沿模型研发，以便竞争对手迎头赶上，并让"
        "达到人类水平的 AI 成为一种普及的商品。",
    ),
    "Anthropic's Fable 5.2 completes 41 percent of real freelance jobs, up from 2.5 percent a year ago": (
        "Anthropic 的 Fable 5.2 完成 41% 的真实自由职业任务，高于一年前的 2.5%",
        "在远程劳动指数（Remote Labor Index）上，Anthropic 的 Fable 5.2 以专业质量完成了"
        "41.3% 的真实自由职业任务，是次优系统 Opus 5.5 与 GPT 6 Astra 的两倍多。一年前"
        "最高分仅为 2.5%。产品设计与动画等领域仍是弱项。",
    ),
}


def main():
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    idx = {it.get("id"): it for it in data.get("items", [])}
    target_ids = {
        "0d752e68f8200c568162669f153b1d73",
        "f315f09536630a7f63e5b1b25ab2941b",
        "e12692107fb07ffcf2bb07b46a6c62b3",
        "d21fee09ae84c9df7246dc9d01b98585",
        "3f939da92f7716041ca6d57fe1742997",
    }
    fixed = 0
    for en, (zh_t, zh_s) in FIXES.items():
        if titles.get(en) != zh_t:
            titles[en] = zh_t
            fixed += 1
        if summaries.get(en) != zh_s:
            summaries[en] = zh_s
        changed = 0
        for it in data.get("items", []):
            if it.get("id") in target_ids and (it.get("title") or "").strip() == en:
                it["title_zh"] = zh_t
                it["summary_zh"] = zh_s
                it["translated"] = True
                it["method"] = "nllb+manual"
                changed += 1
        print("[fix2100] %s -> 回填 %d 条" % (en[:55], changed))

    # 落盘前先备份
    import shutil
    from datetime import datetime
    tag = datetime.now().strftime("%H%M")
    shutil.copy(DATA, DATA + ".bak." + tag + "patrol1205")

    for path, obj in ((T_JSON, titles), (S_JSON, summaries), (DATA, data)):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    print("[fix2100] 定稿 %d 条，覆盖表标题 %d / 摘要 %d"
          % (fixed, len(titles), len(summaries)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
