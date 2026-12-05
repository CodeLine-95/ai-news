# -*- coding: utf-8 -*-
"""23:00 例行巡检质量修复：人工定稿 3 条 NLLB 机翻硬伤。

23:00 整点抓取新增 3 条，机翻存在专名与语句硬伤：
  1) Cloud 2.0：AI primitives 被误译为「人工智能原始人」，应为「AI 基础构件」；
  2) YouTube：Universal Music 被误译为「通用音乐」，Michael Nash 未加间隔号；
  3) Workplace AI in 2027：摘要语句不通顺（「从初级员工的一天中删除第一个草稿」）。
重跑同一引擎无法修复，故写入人工覆盖表（JSON + 代码层同步），
并直接回填 news.json，避免重启前线上仍显示机翻。
"""
import json
import os
import shutil
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

# 英文原标题 -> (定稿中文标题, 定稿中文摘要, 目标条目 id)
FIXES = {
    "Cloud 2.0 builds AI primitives as agents become developers": (
        "云 2.0 兴起：随着智能体成为开发者，AI 基础构件逐步成形",
        "云 2.0 的到来正重演首个公共云时代的剧本：开发者推动采用，安全成为关键门槛，一批新型初创公司在 Amazon Web Services（AWS）之上构建服务。",
        "4c3ec0f1f2a8e2c83cf548e64e2c49a5",
    ),
    "YouTube cuts \"fully AI\" songs from music subscription payouts and adds voice-mimicry detection for artists": (
        "YouTube 将「纯 AI」歌曲排除出音乐订阅分成，并为艺术家新增声音模仿检测",
        "YouTube 今后将把完全由 AI 生成的歌曲排除在音乐订阅分成之外，让更多收入流向人类艺术家。新工具还能检测参与艺术家的歌声是否被 AI 复制。环球音乐（Universal Music）高管迈克尔·纳什（Michael Nash）对这一举措表示欢迎，称粉丝订阅是为了艺术家，而不是为了 AI。",
        "e02d2fc1c500693ade48b853243c2a2e",
    ),
    "Workplace AI in 2027: Companies Will Redesign Jobs Around Tasks Agents Can Do": (
        "2027 年职场 AI：企业将围绕智能体能完成的任务重新设计岗位",
        "拿走初级员工一天里的「初稿」工作，其他事情也会随之改变。员工可能获得更多时间投入更棘手的工作，但也会失去通过反复起草学会识别优质初稿的过程。自动化在改变任务的同时，也改变了练兵场。这使得 2027 年的劳动力规划，比单纯计算节省了多少工时更复杂。",
        "ee6ff70920f4ec32418398d6e47ed90c",
    ),
}


def main():
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    idx = {it.get("id"): it for it in data.get("items", [])}
    changed = 0
    for en, (zh_t, zh_s, tid) in FIXES.items():
        titles[en] = zh_t
        summaries[en] = zh_s
        it = idx.get(tid)
        if it and (it.get("title") or "").strip() == en:
            it["title_zh"] = zh_t
            it["summary_zh"] = zh_s
            it["translated"] = True
            it["method"] = "nllb+manual"
            changed += 1
        else:
            print("[fix2300] 警告：id %s 未匹配或标题不一致：%s" % (tid, en[:60]))
        print("[fix2300] %s -> 回填" % en[:60])

    tag = datetime.now().strftime("%H%M")
    shutil.copy(DATA, DATA + ".bak." + tag + "patrol1205")

    for path, obj in ((T_JSON, titles), (S_JSON, summaries), (DATA, data)):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    print("[fix2300] 定稿 %d 条回填 news.json，覆盖表标题 %d / 摘要 %d"
          % (changed, len(titles), len(summaries)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
