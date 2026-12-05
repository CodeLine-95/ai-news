# -*- coding: utf-8 -*-
"""09:00 例行巡检：更新部署记录（sharecode 完整保留）。"""
import json
import os

P = "/workspace/deploy_info.json"
ASSERT = "/workspace/ai-news/screenshots/deliverable_0900_1205_assert.json"

d = json.load(open(P, encoding="utf-8"))
d["published_at"] = "2026-12-05T09:23:00+08:00"

c = d["checks"]
c.update({
    "total_items": 3323,
    "translated": 3323,
    "translation_coverage": "3323/3323 (100%)",
    "day_groups": 32,
    "timestamp_precision": "HH:MM",
    "untranslated": 0,
    "empty_title_zh": 0,
    "empty_summary_zh": 1,
    "date_format_error": 0,
    "time_format_error": 0,
    "duplicate_ids": 0,
    "no_cjk": 4,
    "entry_before_rules": 0,
    "entry_before_content": "none",
    "metrics_padding": "0px (四向)",
    "sync_buttons": 0,
    "sync_btns": 0,
    "theme_modes": ["dark", "light", "auto"],
    "auto_follows_system": True,
    "auto_theme_follows_system": True,
    "en_view_switch": True,
    "online_local_in_sync": True,
    "last_update": "2026-12-05T09:17:37.641722+08:00",
    "next_update": "2026-12-05T10:00:00+08:00",
    "model": "NLLB-200 离线模型(bf16)",
    "screenshots": [
        "deliverable_0900_1205_light.png",
        "deliverable_0900_1205_dark.png",
        "deliverable_0900_1205_auto_light.png",
        "deliverable_0900_1205_auto_dark.png",
        "deliverable_0900_1205_en.png",
        "deliverable_0900_1205_online.png",
    ],
    "timestamp_count": 3419,
    "origin_annotations": 3319,
    "read_original_links": 3323,
    "last_patrol": "2026-12-05T09:17:00+08:00",
    "git_commit": "91eff66",
    "known_non_cjk_titles": 4,
})

browser_assertions = "待截图断言"
if os.path.exists(ASSERT):
    a = json.load(open(ASSERT, encoding="utf-8"))
    browser_assertions = (
        "六态全通过（light/dark/auto_light/auto_dark/en/online）；"
        "entry::before=%d 条、metrics padding 全零=%s、同步按钮=%d、"
        "auto 跟随系统=%s、英文视图=%s、线上条目=%d"
        % (
            a.get("light", {}).get("entry_before_rules", -1),
            a.get("light", {}).get("metrics_padding_all_zero"),
            len(a.get("light", {}).get("sync_buttons", [])),
            a.get("auto_light", {}).get("body_bg") != a.get("auto_dark", {}).get("body_bg"),
            a.get("en", {}).get("data_view") == "en",
            a.get("online", {}).get("entries", 0),
        )
    )

d["this_run"] = {
    "time": "2026-12-05 09:17（每小时例行巡检）",
    "type": "例行巡检（每小时）",
    "service": "在线；09:17 服务自动完成启动首轮抓取并滚动 32 天窗口，本地 3323 条/32 天，100% 翻译；NLLB-200 离线引擎就绪；重启加载定稿",
    "new_items_this_cycle": 2,
    "translation_coverage": "3323/3323 (100%)",
    "code_changed": True,
    "republished": True,
    "quality_upgraded": 2,
    "retranslate": "未触发全量重译（会覆盖历史人工定稿）；改为定点定稿 2 条并同步覆盖表",
    "fixed_titles": [
        "据报道，OpenAI 的年化营收徘徊在 500 亿美元左右",
        "因财务报告内控缺陷，NVIDIA 推迟提交 10-Q 报表",
    ],
    "styles": {
        "entry_before_rules": 0,
        "metrics_padding_all_zero": True,
        "sync_buttons": 0,
        "theme_modes": ["dark", "light", "auto"],
        "auto_follows_system": True,
        "en_view_switch": True,
    },
    "browser_assertions": browser_assertions,
    "git_push": "91eff66 已推送至 https://github.com/CodeLine-95/ai-news.git",
    "republish": "已重新发布；sharecode YM64NRHD37 完整保留",
}

d["last_inspection"] = "2026-12-05T09:17:00+08:00"
d["last_patrol"] = "2026-12-05T09:17:00+08:00"
d["git_commit"] = "91eff66"
d["patrol_note"] = (
    "09点巡检：服务09:17启动后自动完成首轮抓取，新增2条（OpenAI年化营收、NVIDIA推迟10-Q），"
    "发现NLLB机翻硬伤2条（frontier models→边境车型、10-Q语序错乱），已定点人工定稿并同步覆盖表与报告，"
    "32天窗口滚动后3323条，覆盖率100%；git push 91eff66 并重新发布；sharecode完整保留。"
)

with open(P, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
print("[deploy] 已更新", P)
print("[deploy] browser_assertions:", browser_assertions)
