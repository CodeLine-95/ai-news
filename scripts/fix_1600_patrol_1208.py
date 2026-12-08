# -*- coding: utf-8 -*-
"""1600 巡检：16:00 整点抓取新增 4 条（Unite.AI），
NLLB 机翻出现「拥抱面部」「格洛克」「奥斯」「时代作品」等硬伤，
按原文逐条人工定稿后回填覆盖表与数据文件。

用法：python3 scripts/fix_1600_patrol_1208.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FIXES = [
    {
        "title": "SpaceXSI Sued Over Alleged Use of Millions of Times Works for Grok",
        "title_zh": "《纽约时报》起诉 SpaceXSI，指控其用数百万篇时报作品开发 Grok",
        "summary_zh": (
            "《纽约时报》公司于 2026 年 12 月 7 日在美国加州北区联邦地区法院对 "
            "SpaceX Super Intelligence LLC（简称 SpaceXSI）提起诉讼，指控其未经授权"
            "使用数百万件受版权保护的《纽约时报》作品开发 Grok，并在聊天机器人回答中"
            "复制新闻内容。诉状将训练阶段的复制与实时检索回答分开主张，要求销毁包含"
            "时报作品的模型与训练集，并追究赔偿。"
        ),
    },
    {
        "title": "Amazon Tests RIVR Delivery Robots Alongside Drivers in Austin",
        "title_zh": "亚马逊在奥斯汀与配送员协同测试 RIVR 配送机器人",
        "summary_zh": (
            "亚马逊于 2026 年 12 月 7 日宣布，正在美国得克萨斯州奥斯汀实地测试协同"
            "配送机器人。此前亚马逊在 2026 年收购了专注门到门配送的物理 AI 与机器人公司 "
            "RIVR。小规模试验将检验机器人能否在配送员协同作业下，把包裹从配送车辆送到"
            "客户门口。"
        ),
    },
    {
        "title": "Hugging Face Schedules SSH Host-Key Rotation with Post-Quantum Keys",
        "title_zh": "Hugging Face 计划用后量子密钥轮换 SSH 主机密钥",
        "summary_zh": (
            "Hugging Face 于 2026 年 12 月 8 日宣布，将于 2026 年 12 月 9 日 09:00 UTC "
            "轮换 hf.co、ssh.hf.space 与 ssh.hf.jobs 的 SSH 主机密钥，每组新密钥都包含"
            "一把后量子密钥。使用 SSH 的开发者和自动化流程需信任新的服务器身份；HTTPS "
            "远程地址、令牌与 HTTPS 访问保持不变。这三个端点分别处理 Git over SSH、"
            "Spaces 与 Jobs，轮换适用于以 git@hf 开头的 Git 远程地址。"
        ),
    },
    {
        "title": "Innok Robotics Confirms Listing Completion and Plans Xetra Move",
        "title_zh": "Innok Robotics 确认上市交易完成，计划转至 Xetra",
        "summary_zh": (
            "德国自主移动机器人公司 Innok Robotics Group AG 于 2026 年 12 月 8 日宣布，"
            "已完成上市交易，为国际扩张获得公开市场渠道。相关法律步骤于 2026 年 11 月 "
            "24 日完成：运营公司 Innok Robotics GmbH 的全部股份被注入上市集团，并已在"
            "商业登记簿登记。"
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
