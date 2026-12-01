# -*- coding: utf-8 -*-
"""04:00 例行巡检：同步 deploy_info.json 的巡检结果（保留域名与 sharecode）。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(BASE)
INFO = os.path.join(PARENT, "deploy_info.json")

with open(INFO, "r", encoding="utf-8") as f:
    info = json.load(f)

info["published_at"] = "2026-12-02T04:09:00+08:00"
info["checks"].update({
    "total_items": 3146,
    "translated": 3146,
    "translation_coverage": "3146/3146 (100%)",
    "day_groups": 32,
    "untranslated": 0,
    "empty_title_zh": 0,
    "empty_summary_zh": 1,
    "date_format_error": 0,
    "time_format_error": 0,
    "duplicate_ids": 0,
    "no_cjk": 5,
    "entry_before_rules": 0,
    "entry_before_content": "none",
    "metrics_padding": "0px (四向)",
    "sync_buttons": 0,
    "auto_follows_system": True,
    "online_local_in_sync": True,
    "last_update": "2026-12-02T03:59:49+08:00",
    "next_update": "2026-12-02T05:00:00+08:00",
    "screenshots": [
        "screenshots/线上-0400-1202_默认浅色.png",
        "screenshots/线上-0400-1202_暗黑.png",
        "screenshots/线上-0400-1202_系统自动-跟随暗黑.png",
        "screenshots/线上-0400-1202_系统自动-跟随浅色.png",
        "screenshots/线上-0400-1202_英文原文.png",
    ],
    "empty_summary_note": "1 条源站本身无摘要（iFood），标题已译，非漏译",
    "patrol_note": "04:00例行巡检：后台整点抓取新增10条；NLLB出现Anthropic→人类、Superhuman→超人、Gray Swan→灰色天、Aries→羊座、Soket AI→智能化技术套路、AtlasEdge→亚特拉斯Edge、Bengaluru→孟加拉等专名误译及retained versions/antivirus/encryption paper语义崩坏，10条全部人工定稿并写入data覆盖表+manual_overrides.py；覆盖率100%(3146/3146)；样式断言全绿(entry::before=0、metrics padding四向0、无同步按钮、三主题在线且系统自动动态跟随)；代码已推送GitHub(c8dc2bb)，以SKIP_FIRST_FETCH=1重启加载定稿后重新发布，sharecode完整保留，本地与线上一致。",
    "timestamp_count": 3242,
    "origin_annotations": 3141,
    "read_original_links": 3146,
    "auto_theme_follows_system": True,
    "last_patrol": "2026-12-02T04:00:00+08:00",
    "git_commit": "c8dc2bb",
    "known_non_cjk_titles": 5,
    "sync_btns": 0,
})

info["this_run"] = {
    "time": "2026-12-02 04:00（每小时例行巡检）",
    "type": "例行巡检（每小时）",
    "service": "在线；SKIP_FIRST_FETCH=1重启加载定稿，05:00整点自动抓取",
    "new_items_this_cycle": 10,
    "net_new_items": 10,
    "translation_coverage": "3146/3146 (100%)",
    "code_changed": True,
    "republished": True,
    "quality_upgraded": 10,
    "retranslate": "NLLB-200离线引擎完成10条新条目翻译（含10条历史待重试条目）；10条机翻硬伤人工定稿回填",
    "styles": {
        "entry_before_rules": 0,
        "metrics_padding_all_zero": True,
        "sync_buttons": 0,
        "theme_modes": ["dark", "light", "auto"],
        "auto_follows_system": True,
    },
    "republish_note": "本地与线上数据一致均3146条；sharecode YM64NRHD37 完整保留；无需手动同步。",
    "git_push": "c8dc2bb 已推送至 github.com/CodeLine-95/ai-news",
}

info["last_inspection"] = {
    "time": "2026-12-02T04:00:00+08:00",
    "service_online": True,
    "local_total": 3146,
    "local_translated": 3146,
    "online_total": 3146,
    "online_translated": 3146,
    "coverage": "100%",
    "new_items": 10,
    "net_new": 10,
    "retranslate": True,
    "fixed_items": 10,
}

info["last_patrol"] = "2026-12-02T04:00:00+08:00"

with open(INFO, "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=2)

# 同步一份到项目目录（历史惯例）
with open(os.path.join(BASE, "deploy_info.json"), "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=2)

print("deploy_info.json 已更新：域名=%s sharecode=%s" % (info["domain"], "YM64NRHD37"))
