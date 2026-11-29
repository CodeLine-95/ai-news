# -*- coding: utf-8 -*-
"""00:59 例行巡检：定稿 2 条 NLLB 硬伤（新增批次：ScreenPoint / Rocket）。

同时回写三处，确保部署端持久卷与代码层覆盖表一致、不被重译流程回退：
  1) data/news.json
  2) data/titles_override.json / data/summaries_override.json
  3) manual_overrides.py（代码层）
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")

FIX = {
    "ScreenPoint Launches MammoCloud and Unveils TRI5 Breast Cancer Risk AI": (
        "ScreenPoint 推出 MammoCloud 并发布 TRI5 乳腺癌风险评估 AI",
        "ScreenPoint Medical 于 2026 年 11 月 29 日在 RSNA 2026 上宣布推出 MammoCloud——"
        "一个用于部署其 Transpara 乳腺成像 AI 的云平台，并发布 TRI5 五年期乳腺癌风险评估工具。"
        "MammoCloud 面向未使用第三方放射学平台的医疗机构和筛查项目，让他们能直接接入 "
        "Transpara，同时兼容 ScreenPoint 现有的合作伙伴集成。",
    ),
    "Rocket to Shut Down After Investors Cancel Planned Funding Round": (
        "融资轮被取消后，印度 AI 应用开发平台 Rocket 宣布关停",
        "据 TechCrunch 2026 年 11 月 29 日报道，印度 AI 应用开发初创公司 Rocket 告知用户，"
        "因投资人取消既定融资轮，平台将于 2026 年 12 月 31 日关停。这家总部位于古吉拉特邦的"
        "公司已停止接受新套餐购买，并敦促客户在截止日期前下载自己的代码和数据。",
    ),
}


def update_code_overrides():
    """在 manual_overrides.py 的两个字典末尾插入新条目（幂等）。"""
    p = os.path.join(BASE, "manual_overrides.py")
    src = open(p, encoding="utf-8").read()
    inserted = 0
    # 按字典块定位：在每个字典闭合的 "}\n" 前插入
    for dict_name, idx in (("TITLE_OVERRIDES", 0), ("SUMMARY_OVERRIDES", 1)):
        start = src.find(dict_name + " = {")
        if start < 0:
            print("[warn] 未找到", dict_name)
            continue
        end = src.find("\n}", start)
        if end < 0:
            print("[warn] 未找到", dict_name, "闭合")
            continue
        for en, pair in FIX.items():
            zh = pair[idx]
            if en in src[start:end]:
                continue  # 已存在，跳过
            line = "\n    %r: %r," % (en, zh)
            src = src[:end] + line + src[end:]
            inserted += 1
            # end 位置后移
            end += len(line)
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
    matched = set()
    for it in items:
        en = it.get("title", "")
        if en in FIX:
            matched.add(en)
            title_zh, summary_zh = FIX[en]
            for key, value in (("title_zh", title_zh), ("summary_zh", summary_zh)):
                if it.get(key) != value:
                    it[key] = value
                    it["translated"] = True
                    it["method"] = "nllb+manual"
                    changed += 1
                    print("[fix] %s: %s" % (key, en[:58]))
            tov[en] = title_zh
            sov[en] = summary_zh

    missing = set(FIX) - matched
    if missing:
        print("[warn] 未匹配到条目:", missing)

    json.dump(tov, open(os.path.join(DATA, "titles_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(sov, open(os.path.join(DATA, "summaries_override.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(db, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    update_code_overrides()
    print("[fix] 变更 %d 处 | 覆盖表 标题 %d 条 / 摘要 %d 条"
          % (changed, len(tov), len(sov)))


if __name__ == "__main__":
    main()
