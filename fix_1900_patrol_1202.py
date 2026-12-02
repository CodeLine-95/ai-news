# -*- coding: utf-8 -*-
"""2026-12-02 19:00 例行巡检：定稿本轮新增 3 条 NLLB 机翻缺陷。

问题包括：术语硬伤（CKM Syndrome→CKM 综合症、kidney→脏）、语义崩坏
（a personal AI agent→一个人 AI 智能体、Stanford 漏译）、生硬直译。
沿用既有策略：人工定稿写入 data JSON + data 覆盖表 + 代码层覆盖表，防止下一轮被模型重译覆盖。
"""
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
PY_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "Why the Accuracy of Medical AI Doesn’t Guarantee Product Safety": (
        "医疗 AI 的准确率为何不足以保证产品安全",
        "2026 年 10 月 29 日，美国医学协会（AMA）发布了一份临床 AI 责任框架，"
        "阐明在借助临床 AI 作出决策时责任应如何分担。仅由医生对产品进行监督并不足以保证安全——"
        "如果产品未经充分测试，或临床医生无法正确评估 AI 给出的建议，风险依然存在。",
    ),
    "Stanford AI Study Links CT Fat Density to CKM Syndrome Stages": (
        "斯坦福 AI 研究：CT 脂肪密度与 CKM 综合征分期相关",
        "由斯坦福大学牵头、针对 23020 名成年人的研究发现，在既有 CT 扫描中，"
        "通过 AI 测得的腹部脂肪数量与密度，与心血管-肾脏-代谢（CKM）综合征的分期存在关联。"
        "北美放射学会于 2026 年 12 月 2 日在年会上公布了这一发现。"
        "CKM 综合征把心血管疾病、2 型糖尿病、肾脏疾病与肥胖联系在一起，"
        "其中一个系统的损伤可能影响其他系统。",
    ),
    "Sones Launches a Personal AI Agent That Can Coordinate With Other Agents": (
        "Sones 推出可与其它智能体协同的个人 AI 智能体",
        "个人 AI 助手可以搜索航班、起草消息或建议会面时间。但与他人协调计划更难，"
        "因为对方有自己的偏好、约束，以及可能不愿分享的信息。伦敦初创公司 Sones 正在推出一款个人助理，"
        "据称它能与另一位用户的助理协同，同时核查各自允许披露的内容。"
        "该公司由 Max Derevy 与 Axel Talmet 创立。",
    ),
}


def put_override(path, key, value):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        d = json.load(f)
    d[key] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def upsert_py_dict(src, dict_name, mapping):
    marker = dict_name + " = {"
    start = src.index(marker) + len(marker)
    end = src.index("\n}", start)
    body = src[start:end]
    for en in mapping:
        pat = re.compile(r"^\s*['\"]" + re.escape(en) + r"['\"].*$", re.M)
        body = pat.sub("", body)
    additions = ""
    for en, zh in mapping.items():
        additions += "\n    %r: %r," % (en, zh)
    return src[:start] + body.rstrip("\n") + additions + "\n" + src[end:]


def main():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    n = 0
    for it in data.get("items", []):
        t = it.get("title")
        if t in FIXES:
            zh_t, zh_s = FIXES[t]
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            n += 1

    if n:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    for en, (zh_t, zh_s) in FIXES.items():
        put_override(T_JSON, en, zh_t)
        put_override(S_JSON, en, zh_s)

    if os.path.exists(PY_FILE):
        with open(PY_FILE, "r", encoding="utf-8") as f:
            src = f.read()
        src = upsert_py_dict(src, "TITLE_OVERRIDES",
                             {en: zh_t for en, (zh_t, _) in FIXES.items()})
        src = upsert_py_dict(src, "SUMMARY_OVERRIDES",
                             {en: zh_s for en, (_, zh_s) in FIXES.items()})
        with open(PY_FILE, "w", encoding="utf-8") as f:
            f.write(src)

    import report
    report.main()

    print("[fix_1900_patrol_1202] 已定稿 %d 条（data + 覆盖表 + 代码层 + 报告）" % n)
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
