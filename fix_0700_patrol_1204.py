# -*- coding: utf-8 -*-
"""07:00 例行巡检：人工定稿 4 条 NLLB 误译条目。

本轮 07:00 整点抓取新增 4 条，调度器已用 NLLB 完成翻译，但存在硬伤：
- Vibe-coding 被直译为「振动编码」（应为氛围编程/AI 辅助编程）；
- Anthropic 被译成「人类研究」（把公司名当普通词翻译）；
- Jensen Huang's Story Keeps Changing、MIT Study 标题语序生硬。
全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：基于英文原文重写标题与摘要。

定稿写入 news.json 与两覆盖表，同步重建报告。
"""
import json
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0700patrol1204"

FIX = {
    "Jensen Huang’s Story Keeps Changing": {
        "title_zh": "黄仁勋的说法一再变化",
        "summary_zh": (
            "英伟达首席执行官黄仁勋周四花了三个小时，试图说服美国参议员：他既非不诚实，"
            "也不是危险地天真。"
        ),
    },
    "Vibe-coding startups look to advertising for growth, but spam risks loom": {
        "title_zh": "氛围编程（Vibe Coding）初创公司转向广告寻求增长，但垃圾信息风险隐现",
        "summary_zh": (
            "谷歌支持的初创公司 Emergent 与硅谷初创公司 Replit 正在把 Google Ads 集成进各自的"
            " AI 编程平台，以帮助用户吸引客户。"
        ),
    },
    "MIT Study Identifies Where AI Pregnancy Risk Prediction Could Help": {
        "title_zh": "MIT 研究指出 AI 预测妊娠风险可在哪些方面发挥作用",
        "summary_zh": (
            "麻省理工学院于 2026 年 12 月 3 日报告称，其研究人员与 Kaiser Permanente 北加州分部"
            "利用常规产前数据，评估了机器学习对妊娠并发症的预测能力。该研究基于 10 年间逾 "
            "40 万例妊娠的去标识化记录，识别出部分预测结果的潜在临床用途，但这一早期模型"
            "尚不适用于日常诊疗场景。"
        ),
    },
    "Rumors of the encryption AI apocalypse keep coming": {
        "title_zh": "加密技术被 AI 攻破的「末日论」传闻再起",
        "summary_zh": (
            "警告的措辞愈发严厉。Cloudflare 首席执行官 Matthew Prince 在 X 上写道："
            "「不要忽视这件事，不要低估它。」一篇热门帖子称：「听说了吗……[比特币]恐怕要完了。」"
            "一群全球最具影响力的科技公司宣称，亟需「尽快」采用更先进的加密标准。"
            "加密技术终结的传闻似乎并未平息。上周末，外界一度担忧 Anthropic 一项尚未公布的"
            "研究将攻破基础加密技术；事实证明，事情并未立刻演变成灾难。"
        ),
    },
}


def backup(path):
    if os.path.exists(path):
        shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            it.pop("needs_retranslate", None)
            it.pop("retranslate_attempts", None)
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    # 重建摘要报告，保持与网站数据一致
    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
