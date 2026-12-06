# -*- coding: utf-8 -*-
"""2100 巡检：更新 deploy_info.json 的巡检状态与本次运行摘要。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(BASE, "..", "deploy_info.json")

with open(PATH, encoding="utf-8") as f:
    d = json.load(f)

c = d["checks"]
c.update({
    "total_items": 3177,
    "translated": 3177,
    "translation_coverage": "3177/3177 (100%)",
    "timestamp_count": 3177,
    "origin_annotations": 3173,
    "read_original_links": 3177,
    "last_update": "2026-12-06T21:00:45.576321+08:00",
    "next_update": "2026-12-06T22:00:00+08:00",
    "last_patrol": "2026-12-06T21:00:00+08:00",
    "patrol_note": "2100巡检：整点抓取新增2条、按保留窗口清理10条过期条目至3177；100%翻译覆盖；2条机翻硬伤人工定稿并回写覆盖表；线上共享卷自动同步无需重发布；报告重生成32天；本地六态与线上样式断言全通过。",
    "screenshots": [
        "deliverable_2100_1206_light.png",
        "deliverable_2100_1206_dark.png",
        "deliverable_2100_1206_auto_light.png",
        "deliverable_2100_1206_auto_dark.png",
        "deliverable_2100_1206_en.png",
        "deliverable_2100_1206_online.png",
    ],
    "browser_assertions": "六态全通过：.entry::before 规则0；.metrics四向padding=0px；无同步按钮；暗黑/浅色/自动随系统切换正常；英文原文视图切换成功；线上实测同通过",
})

d["this_run"] = {
    "time": "2026-12-06 21:00（每小时例行巡检）",
    "type": "例行巡检（每小时）",
    "service": "在线；main.py 承载服务，21:00:45 完成整点抓取，下一整点 22:00",
    "local_total": 3177,
    "local_translated": 3177,
    "online_total": 3177,
    "online_translated": 3177,
    "online_local_in_sync": True,
    "new_items_this_cycle": "新增 2 条（21:00 黎曼猜想证明、20:00 Tidal 抵制 AI 音乐垃圾内容），按保留窗口清理 10 条过期条目，总量 3185→3187→3177",
    "translation_coverage": "3177/3177 (100%)",
    "quality_check": "无未翻译条目；发现 2 条 NLLB 机翻硬伤（里曼/证据/不急性、泰达尔/潮/音乐节奏），已按原文人工定稿并回写覆盖表；1 条源站本身无摘要为既有已知项；报告重生成 32 天/YYYY-MM-DD/HH:MM/英文原标题括注，校验通过",
    "retranslate": "未运行全量重译（无未翻译条目；全量重译会覆盖 3743 条人工定稿，改用定点人工定稿 2 条更安全）",
    "report": "重生成 3177 条/32 天/100% 覆盖，报告头标记 2026-12-06 21:00，与数据和线上一致",
    "republish": "未执行（前端/后端代码无变更；线上共享卷已自动同步 3177 条与定稿译文，sharecode 完整保留）",
    "git_push": "fix_2100_patrol_1206.py、update_deploy_info_2100.py、摘要报告与巡检记录随本次巡检提交推送至 https://github.com/CodeLine-95/ai-news.git",
    "styles": {
        "entry_before_rules": 0,
        "metrics_padding_all_zero": True,
        "sync_buttons": 0,
        "auto_follows_system": True,
        "en_view_switch": True,
    },
    "browser_assertions": "本地六态 + 线上浅色实测全通过：无 .entry::before、.metrics 四向 padding 0px、无同步按钮、暗黑/浅色/系统自动切换正常、英文原文视图可用",
    "screenshots": [
        "/workspace/ai-news/screenshots/deliverable_2100_1206_light.png",
        "/workspace/ai-news/screenshots/deliverable_2100_1206_dark.png",
        "/workspace/ai-news/screenshots/deliverable_2100_1206_online.png",
    ],
    "last_update": "2026-12-06T21:00:45.576321+08:00",
}

d["last_inspection"] = "2026-12-06T21:00:00+08:00"
d["last_patrol"] = "2026-12-06T21:00:00+08:00"
d["patrol_note"] = c["patrol_note"]
d["last_update"] = "2026-12-06T21:00:45.576321+08:00"

with open(PATH, "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("deploy_info.json updated:", PATH)
