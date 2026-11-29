# -*- coding: utf-8 -*-
"""07:00 例行巡检：定稿 1 条 NLLB 硬伤（The Verge / Jensen Huang 国会作证）。

NLLB 把 "on-again, off-again CEO" 误译为「上下，下下首席执行官」，
并把 "a suspected Chinese spy" 误译为「被怀疑是中国间的」。
本脚本回写三处，确保部署端持久卷与代码层覆盖表一致、不被重译流程回退：
  1) data/news.json
  2) data/titles_override.json / data/summaries_override.json
  3) manual_overrides.py（代码层）
并重新生成摘要报告。
"""
import json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

EN = "Jensen Huang scheduled to testify before Congress this week"
TITLE_ZH = "黄仁勋（Jensen Huang）计划本周在国会上作证"
SUMMARY_ZH = (
    "英伟达（Nvidia）这位「时隐时现」的首席执行官本周将在国会两院作证。"
    "英伟达总法律顾问 Tim Teter 也将在周三的闭门会议上面临部分众议院委员会成员的质询。"
    "周二，包括情报委员会和外交事务委员会在内的三个不同众议院委员会的成员将与黄仁勋举行私人会面。"
    "预计他将面临强烈质询，内容涉及他与疑似中国间谍 Alice Huang 的关系，"
    "以及公司向可能将芯片走私至中国的中间人出售芯片一事。"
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

    # 重新生成摘要报告
    r = subprocess.run([sys.executable, os.path.join(BASE, "report.py")],
                       cwd=BASE, capture_output=True, text=True)
    print("[report] rc=%d %s" % (r.returncode, (r.stdout or r.stderr)[-300:]))


if __name__ == "__main__":
    main()
