# -*- coding: utf-8 -*-
"""13:00 例行巡检：定稿 1 条 NLLB 译名硬伤（Unite.AI / United Imaging）。

NLLB 把公司名 "United Imaging"（联影医疗）直译成「联合图像/联合影像」，
并把 "Showcases"（展示）误译为「展览会」。本脚本回写三处，确保部署端
持久卷与代码层覆盖表一致、不被重译流程回退：
  1) data/news.json
  2) data/titles_override.json / data/summaries_override.json
  3) manual_overrides.py（代码层）
并重新生成摘要报告。
"""
import json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

EN = "United Imaging Showcases AI-Enabled Imaging Portfolio at RSNA"
TITLE_ZH = "联影医疗在 RSNA 展示 AI 赋能的影像产品组合"
SUMMARY_ZH = (
    "联影医疗（United Imaging）于 2026 年 11 月 29 日在芝加哥举行的北美放射学会"
    "（RSNA）2026 年会上宣布推出 AI 赋能的影像产品组合，其中包括首次亮相的 5T "
    "磁共振成像（MRI）系统，以及面向动态、全身器官成像的 CT 技术。"
    "该公司在 RSNA 展会上的活动将持续至 2026 年 12 月 2 日，地点为麦考密克展览中心"
    "（McCormick Place）。"
)


def update_code_overrides():
    """在 manual_overrides.py 的两个字典末尾插入条目（幂等）。"""
    p = os.path.join(BASE, "manual_overrides.py")
    src = open(p, encoding="utf-8").read()
    inserted = 0
    for dict_name, zh in (("TITLE_OVERRIDES", TITLE_ZH), ("SUMMARY_OVERRIDES", SUMMARY_ZH)):
        start = src.find(dict_name + " = {")
        if start < 0:
            print("[warn] 未找到", dict_name)
            continue
        end = src.find("\n}", start)
        if end < 0:
            print("[warn] 未找到", dict_name, "闭合")
            continue
        if EN in src[start:end]:
            continue
        line = "\n    %r: %r," % (EN, zh)
        src = src[:end] + line + src[end:]
        inserted += 1
    if inserted:
        open(p, "w", encoding="utf-8").write(src)
    print("[fix] 代码层覆盖表新增 %d 条" % inserted)


def main():
    fp = os.path.join(DATA, "news.json")
    with open(fp, encoding="utf-8") as f:
        db = json.load(f)
    items = db["items"] if isinstance(db, dict) else db

    tov = json.load(open(os.path.join(DATA, "titles_override.json"), encoding="utf-8"))
    sov = json.load(open(os.path.join(DATA, "summaries_override.json"), encoding="utf-8"))

    changed = 0
    matched = False
    for it in items:
        if it.get("title", "") != EN:
            continue
        matched = True
        for key, value in (("title_zh", TITLE_ZH), ("summary_zh", SUMMARY_ZH)):
            if it.get(key) != value:
                it[key] = value
                it["translated"] = True
                it["method"] = "nllb+manual"
                changed += 1
                print("[fix] %s: %s" % (key, EN))
        tov[EN] = TITLE_ZH
        sov[EN] = SUMMARY_ZH

    if not matched:
        print("[warn] 未匹配到条目", EN)

    json.dump(tov, open(os.path.join(DATA, "titles_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(sov, open(os.path.join(DATA, "summaries_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(db, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    update_code_overrides()
    print("[fix] 变更 %d 处" % changed)

    r = subprocess.run([sys.executable, os.path.join(BASE, "report.py")],
                       cwd=BASE, capture_output=True, text=True)
    print("[report] rc=%d %s" % (r.returncode, (r.stdout or r.stderr)[-300:]))


if __name__ == "__main__":
    main()
