# -*- coding: utf-8 -*-
"""2200 巡检：更新 deploy_info.json 的本次运行记录。保留 sharecode 与域名。"""
import json
from datetime import datetime

PATH = "/workspace/deploy_info.json"
d = json.load(open(PATH, encoding="utf-8"))

# 保留线上域名与 sharecode 原样，只更新数据/巡检描述
d["checks"].update({
    "total_items": 3171,
    "translated": 3171,
    "translation_coverage": "3171/3171 (100%)",
    "day_groups": 32,
    "timestamp_count": 3171,
    "origin_annotations": 3167,
    "read_original_links": 3171,
    "untranslated": 0,
    "empty_title_zh": 0,
    "empty_summary_zh": 1,
    "date_format_error": 0,
    "time_format_error": 0,
    "duplicate_ids": 0,
    "entry_before_rules": 0,
    "entry_before_content": "none",
    "metrics_padding": "0px (四向)",
    "sync_buttons": 0,
    "sync_btns": 0,
    "theme_modes": ["dark", "light", "auto"],
    "auto_follows_system": True,
    "auto_theme_follows_system": True,
    "online_local_in_sync": True,
    "last_update": "2026-12-06T22:00:16.700688+08:00",
    "next_update": "2026-12-06T23:00:00+08:00",
    "model": "NLLB-200 离线模型(bf16)",
    "screenshots": [
        "deliverable_2200_1206_light.png",
        "deliverable_2200_1206_dark.png",
        "deliverable_2200_1206_auto_light.png",
        "deliverable_2200_1206_auto_dark.png",
        "deliverable_2200_1206_en.png",
        "deliverable_2200_1206_online.png",
    ],
    "empty_summary_note": "1 条源站本身无摘要（2026-11-24 iFood），标题已译，非漏译（既有已知项）",
    "known_non_cjk_titles": 4,
    "en_view_switch": True,
    "browser_assertions": "六态全通过：.entry::before 规则0；.metrics四向padding=0px；无同步按钮；暗黑/浅色/自动随系统切换正常；英文原文视图切换成功；线上实测同通过",
    "sources_silent": ["VentureBeat"],
})

d["this_run"] = {
    "time": "2026-12-06 22:00（每小时例行巡检）",
    "type": "例行巡检（每小时）",
    "service": "在线；main.py 承载服务，22:00:16 完成整点抓取，下一整点 23:00",
    "local_total": 3171,
    "local_translated": 3171,
    "online_total": 3171,
    "online_translated": 3171,
    "online_local_in_sync": True,
    "new_items_this_cycle": "新增 0 条（22:00 时段各源无新发布）；按保留窗口清理 6 条过期条目，3177→3171",
    "translation_coverage": "3171/3171 (100%)",
    "quality_check": "无未翻译条目；定点定稿 2 处历史机翻硬伤：MIT Tech Review「里曼假设→黎曼猜想/第一问题→头号难题」、SiliconANGLE「on-ramp→通向 AI 的入口（原误译为'道'）」；两处同步写入 JSON 覆盖表与 manual_overrides.py 代码层覆盖表并重启加载；1 条源站无摘要为既有已知项；报告重生成 32 天/YYYY-MM-DD/HH:MM/英文原标题括注，校验通过",
    "retranslate": "未运行全量重译（无未翻译条目；全量重译会覆盖大量人工定稿，改用定点人工定稿 2 处更安全）",
    "report": "重生成 3171 条/32 天/100% 覆盖，报告头标记 2026-12-06 22:00，与数据和线上一致",
    "republish": "代码层覆盖表 manual_overrides.py 有变更（修正 2 处旧译），已重新发布使线上加载定稿；sharecode 完整保留",
    "git_push": "代码有变更，按规则推送至 https://github.com/CodeLine-95/ai-news.git",
    "styles": {
        "entry_before_rules": 0,
        "metrics_padding_all_zero": True,
        "sync_buttons": 0,
        "auto_follows_system": True,
        "en_view_switch": True,
    },
    "browser_assertions": "本地六态 + 线上暗黑实测全通过：无 .entry::before、.metrics 四向 padding 0px、无同步按钮、暗黑/浅色/系统自动切换正常、英文原文视图可用",
    "screenshots": [
        "/workspace/ai-news/screenshots/deliverable_2200_1206_light.png",
        "/workspace/ai-news/screenshots/deliverable_2200_1206_dark.png",
        "/workspace/ai-news/screenshots/deliverable_2200_1206_online.png",
    ],
    "last_update": "2026-12-06T22:00:16.700688+08:00",
}

d["last_inspection"] = "2026-12-06T22:00:00+08:00"
d["last_patrol"] = "2026-12-06T22:00:00+08:00"
d["last_update"] = "2026-12-06T22:00:16.700688+08:00"
d["patrol_note"] = "2200巡检：整点抓取完成，22点无新发布、清理6条过期至3171；100%翻译覆盖；定点定稿2处历史机翻硬伤（黎曼猜想/通向AI的入口）并同步JSON与代码层覆盖表；报告重生成32天；本地六态与线上样式断言全通过。"
d["this_run"]["git_push"] = "待推送"

json.dump(d, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("deploy_info.json 已更新；域名:", d["domain"])
print("sharecode_required:", d["sharecode_required"])
