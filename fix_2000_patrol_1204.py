# -*- coding: utf-8 -*-
"""20:00 例行巡检：人工定稿 4 条 NLLB 误译条目。

本轮整点抓取新增 4 条，其中 4 条标题/摘要存在明显机翻硬伤：
- Meta 被译成「测试」，Instagram recommendations 被译成「推」；
- 「机密 Anthropic 和 OpenAI 研究」语序生硬，post-quantum 应译「后量子密码学」；
- Harvey（品牌名）被译成「哈维」，GA-Alliance 组织名未保留；
- OpenAI 营收「失败近 20%」语义错误，应为「较预测低近 20%」。

全量 retranslate.py 会覆盖历史人工定稿，故采用定点定稿：
基于英文原文重写标题与摘要，写入 news.json 与两覆盖表，
再同步重建报告。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2000patrol1204"

FIX = {
    "Meta blocks unlabeled AI content from Instagram recommendations as synthetic influencers flood the platform": {
        "title_zh": "随着合成网红涌入平台，Meta 将未标注的 AI 内容排除出 Instagram 推荐",
        "summary_zh": (
            "Meta 将把 Instagram 上未标注的、照片级逼真的 AI 内容排除出推荐流，并把标注要求"
            "扩大到 AI 生成的图片。重复违规者的整个账号资料将从推荐中移除。不过 Meta 也承认，"
            "其自身的检测技术仍容易出错。"
        ),
    },
    "Confidential Anthropic and OpenAI research prompted the call to move to post-quantum cryptography": {
        "title_zh": "Anthropic 与 OpenAI 的机密研究促使业界呼吁转向后量子密码学",
        "summary_zh": (
            "据《金融时报》报道，OpenAI 与 Anthropic 尚未发表的研究引发了美国机构最新一轮加密"
            "警告。AI 可能比预期更早威胁现有加密标准。报道称，目前广泛使用的 RSA-2048 尚未"
            "受到影响，但美国国家安全局（NSA）已要求两家公司暂停相关研究，并把后续工作限制"
            "在小型团队范围内。"
        ),
    },
    "GA-Alliance Plans Gradual Rollout of Harvey’s Legal AI in 80 Countries": {
        "title_zh": "GA-Alliance 计划在 80 个国家逐步推广 Harvey 法律 AI",
        "summary_zh": (
            "GA-Alliance 于 2026 年 12 月 4 日宣布，已选择 Harvey 的法律 AI 平台，在其国际法律"
            "与税务网络中逐步推广。该部署将服务于覆盖六大洲 80 个国家、逾 2,600 名专业人员的"
            "网络。两家公司称，这项分阶段推广计划可能是同类法律 AI 中地理覆盖范围最广的部署"
            "之一；GA-Alliance 的网络正朝着 100 个国家的规模扩张。"
        ),
    },
    "OpenAI falls nearly 20 percent short of its own revenue forecast ahead of potential IPO, report says": {
        "title_zh": "报道称：潜在 IPO 前，OpenAI 营收较自身预测低近 20%",
        "summary_zh": (
            "OpenAI 的营收比内部预测低了近 20%。由于 GPT-6.2 发布表现疲软，其年化收入停滞在"
            "500 亿美元。与此同时，竞争对手 Anthropic 在 IPO 中融资 810 亿美元。"
        ),
    },
}


def backup(path):
    if os.path.exists(path):
        shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for it in data.get("items", []):
        key = it.get("title", "")
        if key in FIX:
            f = FIX[key]
            it["title_zh"] = f["title_zh"]
            it["summary_zh"] = f["summary_zh"]
            it["method"] = "manual"
            it["translated"] = True
            it.pop("needs_retranslate", None)
            it.pop("retranslate_attempts", None)
            fixed += 1

    for k, v in FIX.items():
        titles[k] = v["title_zh"]
        summaries[k] = v["summary_zh"]

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
