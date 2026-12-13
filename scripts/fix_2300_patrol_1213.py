# -*- coding: utf-8 -*-
"""2026-12-13 23:00 例行巡检：定稿本轮整点窗口新增的 3 条 NLLB 机翻硬伤。

新增条目（iso 21:22 / 22:00 / 22:35）：
  1. The Decoder  GPT-6.3 Astra learned to run a robotic microfilm scanner in 20 minutes
  2. Unite.AI     Mining AI in 2027: Real-Time Ore Decisions Will Reshape Mine Economics
  3. The Decoder  Messy, open-ended tasks might not be the permanent wall for AI that critics expect

NLLB 直译硬伤：
  - "microfilm" 被译成「微膜」，行业术语应为「缩微胶片」；
  - "Computer Use" 被译成「计算机使用」，应保留产品术语并加注；
  - "A tonne of ore is not a uniform input" 被译成「一矿石不是一个均的输入量」；
  - "The gains just arrive later" 被译成「收益仅仅是以后的」，语义崩坏；
  - 尾句 "The article GPT-6." 为源站截断噪声，不进入译文。

定稿后写三层覆盖表（JSON 表 + news.json + 代码层 manual_overrides.py），
保证线上与本地一致、重启后不被模型译文覆盖。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "GPT-6.3 Astra learned to run a robotic microfilm scanner in 20 minutes": {
        "title": "GPT-6.3 Astra 用 20 分钟学会操作机器人缩微胶片扫描仪",
        "summary": "历史学家马克·汉弗里斯（Mark Humphries）的测试中，OpenAI 的 GPT-6.3 Astra 借助「电脑操作」（Computer Use）功能自主学习操作一台缩微胶片扫描仪——从调节焦距和缩放，到为文件命名。系统每页耗时 3.7 秒，每卷成本约 50 美分。AI 智能体正开始走进档案馆，承担需要动手操作的工作。",
    },
    "Mining AI in 2027: Real-Time Ore Decisions Will Reshape Mine Economics": {
        "title": "2027 年采矿业 AI：实时矿石决策将重塑矿山经济性",
        "summary": "一吨矿石并非均质原料。它的硬度、矿物成分与可回收性会决定选厂能产出什么，以及生产成本高低。机器学习模型必须应对这种物理差异——而这种差异往往在物料被搬运、混合或堆存之后才显现。",
    },
    "Messy, open-ended tasks might not be the permanent wall for AI that critics expect": {
        "title": "批评者眼中的 AI 永久壁垒：杂乱、开放式任务或许并非不可逾越",
        "summary": "本杰明·托德（Benjamin Todd）在一篇广泛分析中指出，即便在哲学推理、法律分析这类难以评估的任务上，AI 也在快速进步，只是相关进展出现得稍晚一些。METR 的数据显示，AI 能处理的任务长度每 2 至 5 个月翻一番；托德认为，AI 系统可以通过改进自身的学习算法来加速这一进程。",
    },
}


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", data) if isinstance(data, dict) else data
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    hit = 0
    for it in items:
        eng = it.get("title", "")
        if eng in FINAL:
            f = FINAL[eng]
            it["title_zh"] = f["title"]
            it["summary_zh"] = f["summary"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for eng, f in FINAL.items():
        titles[eng] = f["title"]
        summaries[eng] = f["summary"]

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("定稿完成：news.json 命中 %d 条，覆盖表新增/更新 %d 条" % (hit, len(FINAL)))
    print("覆盖表规模：标题 %d / 摘要 %d" % (len(titles), len(summaries)))


if __name__ == "__main__":
    main()
