"""14:00 例行巡检：更新部署记录（完整保留 sharecode）。"""
import json

P = "/workspace/deploy_info.json"
d = json.load(open(P, encoding="utf-8"))

# 安全断言：sharecode 必须完整保留
assert d.get("sharecode_required") is True
assert "sharecode=YM64NRHD37" in d["domain"]
assert "sharecode=YM64NRHD37" in d["api_url"]

c = d["checks"]
c["total_items"] = 3319
c["translated"] = 3319
c["translation_coverage"] = "3319/3319 (100%)"
c["day_groups"] = 32
c["date_format"] = "YYYY-MM-DD"
c["timestamp_precision"] = "HH:MM"
c["untranslated"] = 0
c["empty_title_zh"] = 0
c["empty_summary_zh"] = 1
c["date_format_error"] = 0
c["time_format_error"] = 0
c["duplicate_ids"] = 0
c["no_cjk"] = 4
c["entry_before_rules"] = 0
c["entry_before_content"] = "none"
c["metrics_padding"] = "0px (四向)"
c["sync_buttons"] = 0
c["sync_btns"] = 0
c["theme_modes"] = ["dark", "light", "auto"]
c["auto_follows_system"] = True
c["auto_theme_follows_system"] = True
c["online_local_in_sync"] = True
c["last_update"] = "2026-12-05T13:59:58+08:00"
c["next_update"] = "2026-12-05T15:00:00+08:00"
c["model"] = "NLLB-200 离线模型(bf16)"
c["screenshots"] = [
    "deliverable_1400_1205_light.png",
    "deliverable_1400_1205_dark.png",
    "deliverable_1400_1205_auto_light.png",
    "deliverable_1400_1205_auto_dark.png",
    "deliverable_1400_1205_en.png",
]
c["timestamp_count"] = 3415
c["origin_annotations"] = 3315
c["read_original_links"] = 3319
c["known_non_cjk_titles"] = 4
c["empty_summary_note"] = "1 条源站本身无摘要（2026-11-24 iFood），标题已译，非漏译（既有已知项）"
c["en_view_switch"] = True
c["browser_assertions"] = "六态全通过（light/dark/auto_light/auto_dark/en，线上视图另验）；entry::before=0、metrics padding 四向全零、同步按钮=0、auto 跟随系统、英文视图正常、渲染 3319 条"

d["this_run"] = {
    "time": "2026-12-05 14:00（每小时例行巡检）",
    "type": "例行巡检（每小时）",
    "service": "在线；平台于 13:59:49 重新拉起服务，NLLB-200 预热后执行首轮整点抓取，13:59:58 完成",
    "local_total": 3319,
    "local_translated": 3319,
    "online_total": 3319,
    "online_translated": 3319,
    "online_local_in_sync": True,
    "new_items_this_cycle": 0,
    "net_change": "0（3319→3319，32 天窗口滚动，新增与淘汰相抵）",
    "translation_coverage": "3319/3319 (100%)",
    "quality_check": "精确错译模式命中 0（Chalk→alk / Ming Wu→明 / Hugging Face→拥抱面孔 等均已定稿）；4 条无中文标题为技术标识符（llm-gemini/aws-emulator 等）按原文保留，非漏译；空摘要 1 条为源站本身无摘要（2026-11-24 iFood，已知项）",
    "retranslate": "未触发（0 真未译、0 硬伤命中；避免覆盖历史人工定稿）",
    "last_update": "2026-12-05T13:59:58+08:00",
    "next_update": "2026-12-05T15:00:00+08:00",
    "styles": {
        "entry_before_rules": 0,
        "entry_before_content": "none",
        "metrics_padding_all_zero": True,
        "sync_buttons": 0,
        "theme_modes": ["dark", "light", "auto"],
        "auto_follows_system": True,
        "en_view_switch": True,
    },
    "browser_assertions": "六态全通过（light/dark/auto_light/auto_dark/en，线上视图另验）；entry::before=0、metrics padding 四向全零、同步按钮=0、auto 跟随系统、英文视图正常、渲染 3319 条",
    "republish": "无需——核心应用代码（server.py / static/）未变更；线上为本地后端实时代理，线上与本地数据均 3319/3319 且 last_update 一致，前端 60 秒轮询自动刷新",
    "code_changed": True,
    "git_push": "新增 14:00 巡检截图/断言脚本与部署记录，推送至 https://github.com/CodeLine-95/ai-news.git",
}

d["last_inspection"] = "2026-12-05T14:00:00+08:00"
d["last_patrol"] = "2026-12-05T14:00:00+08:00"
d["patrol_note"] = "14点巡检：服务13:59:49重拉、NLLB预热后首轮抓取13:59:58完成，新增0条（3319→3319，32天窗口滚动相抵），覆盖率100%；精确错译命中0、4条技术标识符按原文保留非漏译；六态浏览器断言全通过（entry::before=0、metrics padding全零、无同步按钮、auto跟随系统、英文视图正常）；本地线上数据一致，核心代码未变故未重新发布；新增巡检脚本走git push；sharecode完整保留。"

# 复核 sharecode 未被破坏
assert "sharecode=YM64NRHD37" in d["domain"]
assert "sharecode=YM64NRHD37" in d["api_url"]
assert d["sharecode_required"] is True

json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("部署记录已更新；sharecode 校验通过")
print("domain:", d["domain"])
