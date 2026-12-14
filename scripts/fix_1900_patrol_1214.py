# -*- coding: utf-8 -*-
"""1900 巡检：19:00 整点抓取新增 3 条。
其中 2 条为纯技术/产业资讯（InfoQ 伦理与监管、MIT 医生 AI 分身），
NLLB 机翻出现「建议问问公平」「支付面试这些医生的 AI 克隆」等硬伤，
按原文人工定稿后回填覆盖表与数据文件。

The Decoder 一条涉政治敏感表述，保留系统机翻原样，不做主观润色强化。

用法：python3 scripts/fix_1900_patrol_1214.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIXES = [
    {
        "title": "Differences between Ethics and Regulation in AI Development",
        "title_zh": "AI 开发中伦理与监管的区别",
        "summary_zh": (
            "AI 系统的失效会影响到真实的人。在 QCon 伦敦演讲《符合伦理的 AI 是一个工程问题》中，"
            "Clara Higuera 建议把伦理当作一种需要贯穿 AI 全生命周期去工程化实现的工具。"
            "她建议围绕公平性、可解释性与透明度、隐私、安全、可持续性、监控以及问责等问题提出质询，"
            "以便将原则嵌入到你的 AI 系统之中。"
        ),
    },
    {
        "title": "Doctors are getting paid $500 an hour to create AI clones of themselves",
        "title_zh": "医生每小时获酬 500 美元，打造自己的 AI 分身",
        "summary_zh": (
            "制药公司每年向医生支付数十亿美元用于市场调研，试图弄清他们为何如此开药；"
            "但一批初创公司押注一种更便宜、更快的做法：付费采访这些医生的 AI 分身，而非真人。"
            "这些初创公司采访不同专科的医生，了解他们如何做决策，例如如何权衡某种疗法的疗效与副作用，"
            "然后用这些回答训练 AI 模型，使其反应尽可能贴近每一位医生本人。制药公司因此可以付费向这些"
            "分身提问——它们比医生本人成本更低、也更容易接触到——从偏好的癌症疗法到 GLP-1 类药物的"
            "开药习惯，无所不包。"
        ),
    },
]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    t_path = os.path.join(BASE, "data", "titles_override.json")
    s_path = os.path.join(BASE, "data", "summaries_override.json")
    n_path = os.path.join(BASE, "data", "news.json")

    titles = load(t_path)
    summaries = load(s_path)
    for fix in FIXES:
        titles[fix["title"]] = fix["title_zh"]
        summaries[fix["title"]] = fix["summary_zh"]
    save(t_path, titles)
    save(s_path, summaries)

    data = load(n_path)
    n = 0
    for it in data.get("items", []):
        for fix in FIXES:
            if (it.get("title") or "").strip() == fix["title"]:
                it["title_zh"] = fix["title_zh"]
                it["summary_zh"] = fix["summary_zh"]
                it["translated"] = True
                it["method"] = "nllb+manual"
                n += 1
                break
    save(n_path, data)
    print("[fix] 人工定稿回填：覆盖表 %d 处 / news.json %d 条" % (len(FIXES), n))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
