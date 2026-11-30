# -*- coding: utf-8 -*-
"""17:00 例行巡检：同步线上 4 条新资讯到本地，并人工定稿 NLLB 机翻硬伤。

线上持久卷在 16:00 之后抓到 4 条本地缺失的资讯（Bel-0 / Pony.ai /
端到端加密聊天机器人 / MIT 人机协作），机翻质量差。本脚本：
1) 从线上 API 快照把这 4 条并入本地 news.json（按时间排序）；
2) 用人工定稿覆盖标题与摘要，标记 method=nllb+manual；
3) 写入 titles_override.json / summaries_override.json，
   发布后线上启动时 apply_manual_overrides_on_startup 会自动回填。
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
ONLINE_SNAPSHOT = "/tmp/online_news.json"

TITLE_FIX = {
    "An Actual End-to-End Encrypted AI Chatbot Has Arrived—Sort Of":
        "真正端到端加密的 AI 聊天机器人来了——算是吧",
    "Pony.ai Cleared to Test Gen-7 Robotaxis on Changsha Roads":
        "小马智行获批在长沙道路测试第七代 Robotaxi",
    "Belfort Labs Releases Bel-0, an LLM Running Entirely on Encrypted Data":
        "Belfort Labs 发布 Bel-0：完全在加密数据上运行的大语言模型",
    "A new model helps AI and humans team up effectively":
        "新模型帮助 AI 与人类高效协作",
}

SUMMARY_FIX = {
    "An Actual End-to-End Encrypted AI Chatbot Has Arrived—Sort Of":
        "Bel-0 是首个号称支持全同态加密的大型语言模型，但速度慢得离谱、能力也有限。不过，它或许也预示着完全私密 AI 工具的一条新路。",
    "Pony.ai Cleared to Test Gen-7 Robotaxis on Changsha Roads":
        "小马智行（Pony.ai）于 2026 年 11 月 30 日宣布已获得监管批准，不久将在中国中部湖南省会长沙开展第七代（Gen-7）Robotaxi 的道路测试。该批准开启的是测试阶段，而非立即启动商业载客服务。小马智行称，该市的路网是未来商业化推广的基础。",
    "Belfort Labs Releases Bel-0, an LLM Running Entirely on Encrypted Data":
        "Belfort Labs 于 2026 年 11 月 30 日发布 Bel-0 公开研究预览版，可完全在加密数据上运行 Meta 的 Llama 3.1 8B Instruct 模型。公司公布的初始测试数据为：在 8 块 NVIDIA B200 GPU 上，首个 token 耗时 4.8 秒，此后每秒生成 1.7 个 token。Belfort 称 Bel-0 为首个端到端加密的大语言模型。全同态加密（FHE）允许直接在密文上计算。",
    "A new model helps AI and humans team up effectively":
        "即便是最强的 AI 助手，如果人类没有意识到 AI 说的正是自己已经知道的东西，也无法提升其决策准确率；事实上，这种误解还会损害团队表现。这是 MIT 一项新研究的关键发现，该研究探索了人类如何与 AI 助手有效协作——例如放射科医生在诊断时参考 AI 建议，或房地产经纪人用 AI 评估房价。研究人员构建了一个建模框架，刻画了人类的行为偏差与 AI 模型的底层机制如何共同决定协作结果。框架显示，如果人类没有察觉 AI 正在强化自己的既有信念（尤其是错误信念），人机团队的表现可能不进反退。",
}


def main():
    with open(ONLINE_SNAPSHOT, encoding="utf-8") as f:
        online = json.load(f)
    online_items = online["items"]

    fp = os.path.join(DATA, "news.json")
    with open(fp, encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"]
    local_ids = {it["id"] for it in items}

    added = 0
    for it in online_items:
        if it["id"] not in local_ids:
            items.append(dict(it))
            local_ids.add(it["id"])
            added += 1
    items.sort(key=lambda x: (x.get("date", ""), x.get("time", "")), reverse=True)

    hit = 0
    for it in items:
        t = it.get("title", "")
        changed = False
        if t in TITLE_FIX and it.get("title_zh") != TITLE_FIX[t]:
            it["title_zh"] = TITLE_FIX[t]
            changed = True
        if t in SUMMARY_FIX and it.get("summary_zh") != SUMMARY_FIX[t]:
            it["summary_zh"] = SUMMARY_FIX[t]
            changed = True
        if changed:
            it["translated"] = True
            it["method"] = "nllb+manual"
            hit += 1

    db["total_fetched"] = len(items)

    for name, patch in (("titles_override.json", TITLE_FIX), ("summaries_override.json", SUMMARY_FIX)):
        p = os.path.join(DATA, name)
        with open(p, encoding="utf-8") as f:
            ov = json.load(f)
        ov.update(patch)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(ov, f, ensure_ascii=False, indent=2)

    with open(fp, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

    print("merged new items:", added, "/ fixed entries:", hit, "/ total:", len(items))


if __name__ == "__main__":
    main()
