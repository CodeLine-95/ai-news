# -*- coding: utf-8 -*-
"""21:00 例行巡检：人工定稿本轮 21:00 抓取的 5 条新增条目。

NLLB 专名/数字误译：
  - Aikido Security 被音译成「爱基多安全」，$370M / $4B 被译成「370 亿美元 / 4 亿美元」
  - Meta 的「Fall Short（不力/未达标）」被译成「短暂」
  - Scale AI 被译成「规模人工智能」，side-letter（附函）被译成「字母工具」
  - GPTZero / Cloudflare 标题语序生硬，摘要数字与术语不顺

定稿写入 news.json 与两覆盖表，同步代码层覆盖表并重建报告。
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
STAMP = "2100patrol1203"

FIX = {
    "Aikido Security Raises $370M Series C at $4B Valuation to Expand Its Team": {
        "title_zh": "Aikido Security 以 40 亿美元估值完成 3.7 亿美元 C 轮融资，扩充团队",
        "summary_zh": (
            "Aikido Security 于 2026 年 12 月 3 日宣布，由 PSG 领投的 C 轮融资筹集 3.7 亿"
            "美元，估值达 40 亿美元。公司计划用这笔资金扩充团队、深化产品中心，并增设创始人"
            "与首席技术官岗位。本轮距 Aikido 2026 年 1 月 14 日宣布的 B 轮融资仅十个月——"
            "当时其以 10 亿美元估值筹集 6000 万美元。根据两轮公司公告计算，最新估值约为上一轮的四倍。"
        ),
    },
    "Meta’s Scam-Ad Safeguards Fall Short in Preliminary EU DSA Findings": {
        "title_zh": "欧盟 DSA 初步认定：Meta 反诈骗广告措施不力",
        "summary_zh": (
            "欧盟委员会于 2026 年 12 月 3 日公布初步调查结论，认定 Meta 未充分处理 Facebook "
            "与 Instagram 上的诈骗广告，违反《数字服务法》（DSA），其中包括利用 AI 生成公众"
            "人物形象冒充的广告。调查发现，数以百万计的欺诈性广告在欧盟产生数十亿次展示，"
            "使用户面临严重财产损失风险。该结论尚不构成最终违规裁决。"
        ),
    },
    "GPTZero Flags 41.6% of LinkedIn Posts Scanned as AI-Written": {
        "title_zh": "GPTZero：所扫描的 LinkedIn 帖子中 41.6% 被判定为 AI 生成",
        "summary_zh": (
            "GPTZero 于 2026 年 12 月 3 日报告，其 AI Vision 工具在 2026 年 6 月至 10 月扫描的"
            " 550 万条 LinkedIn 帖子中，将 41.6% 标记为 AI 生成，为受检五个社交平台中占比最高。"
            "Facebook 以 24.8% 居次，其后为 X（13.1%）、YouTube（5.1%）和 Reddit（4.4%）。"
            "另有 5.4% 的 LinkedIn 帖子被标记为人机混合创作。"
        ),
    },
    "Scale AI Develops Custom Side-Letter Tool for Simpson Thacher": {
        "title_zh": "Scale AI 为 Simpson Thacher 律所定制私募基金附函工具",
        "summary_zh": (
            "Scale AI 于 2026 年 12 月 3 日宣布与律师事务所 Simpson Thacher & Bartlett 合作，"
            "为其打造定制 AI 产品，首款是私募基金设立用的附函（side-letter）工具。公司初步"
            "估计，该工具可将首稿撰写时间缩短最多 50%。首批产品面向私募股权基金募集过程中"
            "文档工作量大的环节。"
        ),
    },
    "Cloudflare Accelerates Full Post-Quantum Migration by Two Years": {
        "title_zh": "Cloudflare 将全面后量子迁移目标提前两年",
        "summary_zh": (
            "Cloudflare 于 2026 年 12 月 3 日宣布，将在 2027 年底前让所有产品与内部基础设施"
            "全面完成后量子化，较此前设定的 2029 年目标提前两年。关键供应商也将被要求采用"
            "后量子密码保护 Cloudflare 的数据。公司将此次加速归因于自身风险评估及政府 2026 年"
            "12 月 2 日的声明。"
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
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新")
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)
    subprocess.run([sys.executable, os.path.join(BASE, "scripts", "regen_overrides.py")],
                   check=True)
    subprocess.run([sys.executable, os.path.join(BASE, "report.py")], check=True)


if __name__ == "__main__":
    main()
