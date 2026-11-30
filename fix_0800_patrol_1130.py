# -*- coding: utf-8 -*-
"""08:00 例行巡检：定稿 1 条 NLLB 译名硬伤（Simon Willison / Lenny's Podcast）。

NLLB 把 "Lenny" 在同一条目里译成两个译名：标题「列尼」、摘要「莱尼」，
且摘要缺标点、行文生硬。本脚本回写三处，确保部署端持久卷与代码层覆盖表
一致、不被重译流程回退：
  1) data/news.json
  2) data/titles_override.json / data/summaries_override.json
  3) manual_overrides.py（代码层）
并重新生成摘要报告。
"""
import json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

EN = "Lenny's Podcast: Coding is solved—now what do we do? - Simon Willison"
TITLE_ZH = "莱尼的播客：编码问题已经解决，接下来我们该做什么？——西蒙·威利森"
SUMMARY_ZH = (
    "今天早上我第二次做客莱尼·拉希茨基（Lenny Rachitsky）的播客（录制于 11 月 16 日），"
    "延续了我们 4 月份的那次对话。我们聊了过去十二个月里软件工程因编码智能体的广泛采用"
    "而发生了哪些变化。节目中莱尼问我，是否还会继续需要经验丰富的工程师。"
    "我回答说：这里涉及很多技能——理解什么可以构建、什么是值得构建的好点子、"
    "其中的权衡是什么、哪些特性最重要、如何确保性能与安全性，诸如此类。"
    "这些都属于工程师的职责。唯一正在消失的那项职责，是坐下来敲代码的能力。"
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
