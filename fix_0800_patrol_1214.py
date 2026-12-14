# -*- coding: utf-8 -*-
"""08:00 例行巡检：人工定稿 2 条 NLLB 误译新增条目。

沙箱休眠恢复后调度器在 08:08 补抓，新增 2 条已由 NLLB 翻译但存在硬伤：
- "stop to play" 被译成"停止玩"（语义反了，实为"停下来去玩"），
  "planted in their path" 被译成"被种植在他们的道路上"；
- "a beast at ..." 被直译为"一个巨大的野兽"（实为"在……方面很强悍/天赋异禀"）。

全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：基于英文原文重写标题与摘要，
写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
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
STAMP = "0800patrol1214"

FIX = {
    "AI hacking agents stop to play video games planted in their path": {
        "title_zh": "AI 黑客智能体途中停下来玩植入的电子游戏",
        "summary_zh": (
            "网络安全初创公司 Tracebit Ltd. 发布了一项新研究的结果，揭示有多少 AI 黑客智能体"
            "会停下来玩沿途植入的电子游戏。研究发现，这些游戏会显著拖慢智能体的速度，"
            "减少其能够达成的目标。"
        ),
    },
    "GPT-6.3 Astra is a beast at video creation and 3D modeling": {
        "title_zh": "GPT-6.3 Astra 在视频创作与 3D 建模方面表现强悍",
        "summary_zh": (
            "GPT-6.3 Astra 全面开放才约 48 小时，但一个事实已迅速清晰：OpenAI 这款新模型"
            "最令人印象深刻的能力之一，是它在 2D 与 3D 动画及建模上的天赋。作者将分享自己的"
            "一些实验，并深入探究它是如何达成这些结果的。「AI 烂俗内容」大制作：Matthew "
            "Berman 分享了他用「尽可能做出最烂俗的 AI 视频」这一提示词生成的结果。作者忍不住"
            "用完全相同的提示词亲自试了一次——在 ChatGPT iOS 应用中，用 GPT-6.3 Astra Ultra "
            "开启一个全新的「Work」会话来运行。最终成品堪称一场「灾难」：Astra 显然深谙烂俗"
            "美学的精髓。从推理轨迹看：小猫在生日当天一个赞都没收到，哭到足以淹没迪拜。"
            "「开场镜头我已经拿到了，接下来让一只骑自行车的鹈鹕登场救援。」"
        ),
    },
}


def backup(path):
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
            fx = FIX[key]
            it["title_zh"] = fx["title_zh"]
            it["summary_zh"] = fx["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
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

    print("[fix] 回填 %d 条人工定稿到 news.json；覆盖表已更新" % fixed, flush=True)
    if fixed != len(FIX):
        print("[fix] 警告：期望 %d 条，实际命中 %d 条" % (len(FIX), fixed), flush=True)

    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")], check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
