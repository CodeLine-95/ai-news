# -*- coding: utf-8 -*-
"""09:00 巡检补定稿：重启后首轮抓取新增 1 条的机翻硬伤。

NLLB 误译：
  - GoDaddy→「谷歌」（公司名张冠李戴）
  - penetration testing→「透测试」（漏字，应为渗透测试）
人工定稿后同步写入 data/news.json 与 JSON 覆盖表，再固化到代码层。
"""
import json
import os
import shutil
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0925patrol1203"
TZ = timezone(timedelta(hours=8))

FIX_BY_PREFIX = {
    "GoDaddy Uses OpenAI Daybreak": (
        "GoDaddy 使用 OpenAI Daybreak 实现安全测试自动化",
        "OpenAI 在 2026 年 12 月 2 日发布的客户案例中表示，GoDaddy 正使用 OpenAI Daybreak 支撑一个 AI 辅助渗透测试平台。"
        "该系统会自动测试每一款新产品和重大功能改进，把安全检查融入交付流程。"
        "GoDaddy 帮助数百万创业者保护域名、建立网络存在并接受付款，这套安全方案旨在保护基于这些服务建立的企业。",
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
    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    hits = 0
    matched = set()
    for it in data.get("items", []):
        title = it.get("title") or ""
        for prefix, (zh_t, zh_s) in FIX_BY_PREFIX.items():
            if title.startswith(prefix):
                it["title_zh"] = zh_t
                it["summary_zh"] = zh_s
                it["translated"] = True
                it["method"] = "manual"
                t[title] = zh_t
                s[title] = zh_s
                hits += 1
                matched.add(prefix)
                break

    now = datetime.now(TZ).replace(second=0, microsecond=0)
    data["last_update"] = now.isoformat()
    data["next_update"] = (now.replace(minute=0) + timedelta(hours=1)).isoformat()
    save(DATA, data)
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX_BY_PREFIX)))
    if set(FIX_BY_PREFIX) - matched:
        print("[fix] 未命中:", set(FIX_BY_PREFIX) - matched)
    print("[fix] 覆盖表 标题 %d / 摘要 %d" % (len(t), len(s)))
    return 0 if hits == len(FIX_BY_PREFIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
