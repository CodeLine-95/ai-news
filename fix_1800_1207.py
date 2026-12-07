# -*- coding: utf-8 -*-
"""2026-12-07 18:00 例行巡检：本轮补跑新增 3 条 NLLB 机翻硬伤人工定稿。

流程：把人工定稿写入 titles_override.json / summaries_override.json（持久权威表），
再直接回填到 data/news.json 当前条目，保证数据文件与覆盖表一致。
随后通过 /api/refresh 让服务端内存同步并重生成报告。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "US intelligence wants new limits on AI research that could one day help crack the internet's encryption":
        "美国情报机构拟对可能破解互联网加密的 AI 研究施加新限制",
    "Arondite Raises $30M Series A to Expand Cobalt AI Across Europe":
        "国防科技公司 Arondite 完成 3000 万美元 A 轮融资，将 Cobalt AI 拓展至全欧洲",
    "Why AI Is Illogically Drawn to Human Hands":
        "为何 AI 会不合逻辑地被人类手部吸引",
}

SUMMARY_FIX = {
    "US intelligence wants new limits on AI research that could one day help crack the internet's encryption":
        "在 Anthropic、OpenAI 与 Google 报告称可能破解加密的数学方法取得出乎意料的快速进展后，美国国家安全局（NSA）正考虑限制 AI 辅助的密码学研究。根据 OpenAI 与 Anthropic 的联合声明，目前并无直接威胁，所发现的弱点也不影响抗量子加密标准。尽管如此，美国政府仍要求各实验室暂停相关工作。",
    "Arondite Raises $30M Series A to Expand Cobalt AI Across Europe":
        "英国国防科技公司 Arondite 于 2026 年 12 月 7 日宣布完成由 HV 领投的 3000 万美元 A 轮融资，用于加速其 Cobalt AI 任务编排平台的研发，并将业务拓展至欧洲各地的新任务、新行业与盟国。此轮融资紧随 2026 年 12 月 2 日披露的 310 万英镑英国政府合同之后，该技术旨在让国防用户无需更换底层系统即可切换 AI 模型。",
    "Why AI Is Illogically Drawn to Human Hands":
        "随着计算机视觉在消费与商业领域的 AI 进展中愈发重要，模型理解人们在图像与视频中视线落点的能力也将愈发关键——相关应用包括人机交互、自动驾驶、监控、零售分析、社交行为分析以及 AI 驱动的辅助技术等。",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("定稿并回填条目:", applied)
    print("覆盖表 titles/summaries:", len(titles), len(summaries))


if __name__ == "__main__":
    main()
