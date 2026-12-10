import json

P = "/workspace/deploy_info.json"
d = json.load(open(P, encoding="utf-8"))

now = "2026-12-11 06:00（每小时例行巡检，06:00 整点维护）"
this_run = {
    "time": now,
    "type": "例行巡检（每小时）",
    "service": "在线；本地与线上均 3403 条且 100% 翻译；NLLB-200 引擎就绪；06:00 整点抓取新增 6 条已逐条人工定稿，下一整点 07:00 自动抓取",
    "local_total": 3403,
    "local_translated": 3403,
    "online_total": 3403,
    "online_translated": 3403,
    "new_items_this_cycle": "06:00 整点抓取新增 6 条（3400→3406），全部逐条人工定稿；32 天滚动窗口滚出 3 条旧条目，净结果 3403 条；今日 2026-12-11 累计 70 条",
    "quality_gate": "0 条真未译、0 条缺中文译文、0 条日期/时间格式错误；3403/3403 全部英译中完成",
    "quality_fix": "6 条新增逐条人工定稿回填 NLLB 硬伤：Conduct $1.35B 金额误译为『1.35亿』→改为『13.5亿美元』、Here is→『在这里』→『…是这样的』、Jensen Huang 人名统一『黄仁勋』、Google 工程师摘要截断『步伐不』补全、REMATIQ『雷马蒂克』→保留品牌名、Adobe『亚多贝/亚博』→『Adobe』；三层覆盖表同步（标题 4301/摘要 4305）",
    "retranslate": "未运行 retranslate.py（无未翻译条目；全量重译会覆盖存量定稿），采用 fix_0600_1211.py 确定性回填",
    "report": "重生成 3403 条 / 32 天 / 100% 覆盖，按天分组 YYYY-MM-DD，每条 HH:MM，中文译文为主并括注英文原题",
    "css_checks": "七视图浏览器实测：entry::before 规则 0、伪元素 content=none、.metrics 四向 padding=0px、无同步按钮（本地默认浅色/暗黑/系统自动-跟随暗黑/系统自动-跟随浅色/英文原文/移动端 + 线上）",
    "theme_checks": "light/dark/auto 三模式可用；auto 跟随系统实测正确（深色系统→dark、浅色系统→light）；英文原文视图可用",
    "git_push": "manual_overrides.py + 覆盖表 + 报告 + 定稿脚本已推送 github.com/CodeLine-95/ai-news.git (main)",
    "republish": "已重新发布，sharecode 完整保留",
    "screenshots": [
        "/workspace/ai-news/screenshots/0600_1211_patrol_默认浅色.png",
        "/workspace/ai-news/screenshots/0600_1211_patrol_暗黑.png",
        "/workspace/ai-news/screenshots/0600_1211_patrol_系统自动-跟随暗黑.png",
        "/workspace/ai-news/screenshots/0600_1211_patrol_系统自动-跟随浅色.png",
        "/workspace/ai-news/screenshots/0600_1211_patrol_英文原文.png",
        "/workspace/ai-news/screenshots/0600_1211_patrol_移动端.png",
        "/workspace/ai-news/screenshots/0600_1211_patrol_线上.png",
    ],
    "translation_coverage": "3403/3403 (100%)",
}
d["this_run"] = this_run
d["latest_run"] = this_run
d["last_inspection"] = this_run
d["last_patrol"] = now
if "checks" in d:
    d["checks"]["total_items"] = 3403
    d["checks"]["translated"] = 3403
    d["checks"]["local_total"] = 3403
    d["checks"]["local_translated"] = 3403
    d["checks"]["online_total"] = 3403
    d["checks"]["online_translated"] = 3403
    d["checks"]["coverage"] = "100%"
    d["checks"]["untranslated"] = 0
    d["checks"]["translation_coverage"] = "3403/3403 (100%)"
    d["checks"]["last_update"] = "2026-12-11T06:00:09+08:00"

json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("deploy_info.json updated; domain =", d.get("domain"))
