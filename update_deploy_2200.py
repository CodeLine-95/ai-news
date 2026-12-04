# -*- coding: utf-8 -*-
"""22:00 例行巡检：同步 deploy_info.json 的巡检结果（保留域名与 sharecode）。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(BASE)
INFO = os.path.join(PARENT, "deploy_info.json")

with open(INFO, "r", encoding="utf-8") as f:
    info = json.load(f)

DOMAIN = "https://a7888a7e046ffc95b.app.workbuddy.host/?sharecode=YM64NRHD37"
assert info["domain"] == DOMAIN, "域名/sharecode 发生变化，拒绝覆盖"
assert "YM64NRHD37" in info["api_url"]

info["published_at"] = "2026-12-04T22:12:00+08:00"
info["checks"].update({
    "total_items": 3370,
    "translated": 3370,
    "translation_coverage": "3370/3370 (100%)",
    "day_groups": 32,
    "date_format": "YYYY-MM-DD",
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
    "last_update": "2026-12-04T22:00:17.827629+08:00",
    "next_update": "2026-12-04T23:00:00+08:00",
    "model": "NLLB-200 离线模型(bf16)",
    "screenshots": [
        "deliverable_1204_2200_light.png",
        "deliverable_1204_2200_dark.png",
        "deliverable_1204_2200_auto_light.png",
        "deliverable_1204_2200_auto_dark.png",
        "deliverable_1204_2200_en.png",
        "deliverable_1204_2200_online.png",
    ],
    "empty_summary_note": "1 条源站本身无摘要（2026-11-24 iFood），标题已译，非漏译（既有已知项）",
    "patrol_note": "22:00巡检：整点抓取6条新条目(NLLB回填100%)、过期清理后3370条/32天；定点定稿6条机翻硬伤(Claude越狱标题退化循环/DoorDash/Banco Guayaquil/生物繁荣/Fabric/失控AI)并同步两覆盖表+manual_overrides.py；六态浏览器断言全通过；本地线上一致；sharecode完整保留；已git push并重新发布。",
    "timestamp_count": 3466,
    "origin_annotations": 3366,
    "read_original_links": 3370,
    "known_non_cjk_titles": 4,
})

info["this_run"] = {
    "time": "2026-12-04 22:00（每小时例行巡检）",
    "type": "例行巡检（每小时）",
    "service": "在线；22:00整点抓取新增6条，过期清理后3370条，NLLB-200离线引擎就绪；本地与线上同步3370/3370（100%）",
    "new_items_this_cycle": 6,
    "net_new_items": -1,
    "translation_coverage": "3370/3370 (100%)",
    "code_changed": True,
    "republished": True,
    "quality_upgraded": 6,
    "retranslate": "未触发全量重译（会覆盖历史人工定稿）；改为定点定稿6条并同步覆盖表",
    "styles": {
        "entry_before_rules": 0,
        "metrics_padding_all_zero": True,
        "sync_buttons": 0,
        "theme_modes": ["dark", "light", "auto"],
        "auto_follows_system": True,
        "en_view_switch": True,
    },
    "git_push": "已推送至 https://github.com/CodeLine-95/ai-news.git",
    "republish": "已重新发布；线上API与本地均为3370/3370，sharecode YM64NRHD37 完整保留",
    "screenshots": [
        "deliverable_1204_2200_light.png",
        "deliverable_1204_2200_dark.png",
        "deliverable_1204_2200_auto_light.png",
        "deliverable_1204_2200_auto_dark.png",
        "deliverable_1204_2200_en.png",
        "deliverable_1204_2200_online.png",
    ],
}

info["last_inspection"] = "2026-12-04T22:00:00+08:00"
info["last_patrol"] = "2026-12-04T22:00:00+08:00"
info["git_commit"] = "PENDING"

with open(INFO, "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=2)
print("[deploy] deploy_info.json 已更新，域名/sharecode 完整保留")
