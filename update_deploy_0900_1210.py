# -*- coding: utf-8 -*-
"""09:00 巡检：更新平台 /workspace/deploy_info.json（域名与 sharecode 原样保留）。"""
import json

P = "/workspace/deploy_info.json"
d = json.load(open(P, encoding="utf-8"))

d["published_at"] = "2026-12-10 09:25"
d["checks"].update({
    "total_items": 3398,
    "translated": 3398,
    "translation_coverage": "3398/3398 (100%)",
    "day_groups": 32,
    "date_format": "YYYY-MM-DD",
    "timestamp_precision": "HH:MM",
    "untranslated": 0,
    "empty_summary_zh": 1,
    "date_format_error": 0,
    "time_format_error": 0,
    "duplicate_ids": 0,
    "last_update": "2026-12-10T09:19:47.991569+08:00",
    "next_update": "2026-12-10T10:00:00+08:00",
    "entry_before_rules": 0,
    "entry_before_content": "none",
    "metrics_padding": "0px (四向)",
    "sync_buttons": 0,
    "theme_modes": ["dark", "light", "auto"],
    "auto_follows_system": True,
    "online_local_in_sync": True,
    "origin_annotations": 3394,
    "read_original_links": 3399,
    "screenshots": [
        "/workspace/ai-news/0900_1210_patrol_默认浅色.png",
        "/workspace/ai-news/0900_1210_patrol_暗黑.png",
        "/workspace/ai-news/0900_1210_patrol_系统自动-跟随暗黑.png",
        "/workspace/ai-news/0900_1210_patrol_系统自动-跟随浅色.png",
        "/workspace/ai-news/0900_1210_patrol_英文原文.png",
        "/workspace/ai-news/0900_1210_patrol_线上.png",
    ],
    "browser_assertions": (
        "09:00 六视图实测全绿：entry::before=0、伪元素content=none、"
        ".metrics四向padding=0px、3398条、auto跟随暗->dark/浅->light、"
        "英文原文视图viewMode=en、三主题正常、无同步按钮；"
        "线上API 3398/3398且6条定稿译文全部同步(polished_titles_present=6)"
    ),
    "last_patrol": "2026-12-10 09:00（每小时例行巡检）",
    "new_items_this_run": 6,
    "manual_polish_this_run": 6,
    "git_commit": "60fcebd",
})

d["this_run"] = {
    "time": "2026-12-10 09:00（每小时例行巡检，09:19 抓取落盘）",
    "type": "例行巡检（每小时）",
    "service": "在线；09:19 平台重启后首轮抓取净增6条至3398条，SKIP_FIRST_FETCH=1 重启加载定稿，本地线上一致",
    "local_total": 3398,
    "local_translated": 3398,
    "online_total": 3398,
    "online_translated": 3398,
    "online_local_in_sync": True,
    "new_items_this_cycle": (
        "净增6条：博通AI芯片收入增245%、博通Q4业绩超预期、英伟达10-Q新警告、"
        "Datasette本地大模型(Qwen)、datasette-llama-server-mac 1.1.1a0、"
        "datasette-llama-server 0.1a0"
    ),
    "translation_coverage": "3398/3398 (100%)",
    "quality_check": (
        "定稿6条NLLB机翻硬伤：Broadcom→广播公司、Qwen/LLM→法律法学院、"
        "Datasette→数据组/数据区、Wall Street目标$3→3.9美元、GGUF/API端点误译等；"
        "三层覆盖(news.json+两JSON表+manual_overrides.py代码层)同步"
    ),
    "retranslate": "未运行retranslate.py（无未翻译条目；6条新增均人工定稿回填，全量重译会覆盖存量定稿）",
    "report": "重生成3398条/32天/100%覆盖，按天分组YYYY-MM-DD，每条HH:MM，中文译文为主并括注英文原题",
    "css_checks": "entry::before规则数0、伪元素content=none、.metrics四向padding=0px、无同步按钮（六视图浏览器实测全绿）",
    "theme_checks": "light/dark/auto三模式可用；auto跟随系统（深色系统→dark、浅色系统→light实测正确），英文原文视图可用(viewMode=en)",
    "git_push": "60fcebd 已推送至 github.com/CodeLine-95/ai-news.git (main)",
    "republish": "代码层覆盖表变更已重新发布；sharecode完整保留",
}

json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] deploy_info 已更新；域名:", d["domain"])
print("[OK] api_url:", d["api_url"])
print("[OK] sharecode_required:", d["sharecode_required"])
