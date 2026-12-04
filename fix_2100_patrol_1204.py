# -*- coding: utf-8 -*-
"""21:00 例行巡检：人工定稿 6 条 NLLB 机翻硬伤。

21:00 整点调度把上一轮遗留的 6 条待翻条目批量补齐（nllb），但其中多条存在
明显机翻硬伤：
- Douyin（抖音）被译成「谷歌」，AI Avatars 被译成「AI 阿瓦达」，出现「杜帐户」；
- Model Routing 被译成「模式路由」，in Python 被错接成「PythonLLM」；
- Reframing reality 摘要把 neither entirely real nor entirely AI fake 语义译反，
  The Verge 被译成「边缘人工智能」；
- 其余 3 条（Google 加密 / Finance / CircleCI）语序生硬、术语不准。

全量 retranslate.py 会覆盖历史人工定稿，故沿用定点定稿：
基于英文原文重写标题与摘要，写入 news.json 与两覆盖表，再同步代码层覆盖表，
最后重建报告。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2100patrol1204"

FIX = {
    "Douyin Launches CLIs for AI Agents to Manage Accounts and AI Avatars": {
        "title_zh": "抖音推出面向 AI 智能体的 CLI，用于管理账号与 AI 虚拟形象",
        "summary_zh": (
            "抖音开放平台于 2026 年 12 月 4 日宣布推出命令行界面（CLI）工具，为兼容的 AI "
            "智能体提供三项能力：分析并管理已授权的个人抖音账号、创建并运营 AI 虚拟形象，"
            "以及构建互动式兴趣卡片项目。这些工具可配合能够执行命令行指令的通用智能体"
            "平台使用，包括 Trae 与 Doubao Work。"
        ),
    },
    "Google is forcing websites to upgrade their encryption by March 2027 or face full-screen Chrome warnings": {
        "title_zh": "谷歌要求网站在 2027 年 3 月前升级加密，否则将面临 Chrome 全屏警告",
        "summary_zh": (
            "自 2027 年 3 月 15 日起，Chrome 将不再信任在根证书或中间证书中使用 ECDSA "
            "P-256 密钥的证书链。受影响网站的访客将看到整页警告。谷歌表示，此举将加快"
            "向后量子密码学的过渡。美国国家安全局（NSA）、网络安全与基础设施安全局"
            "（CISA）以及德国联邦信息安全办公室（BSI）均警告称，AI 可能使现有加密系统"
            "面临风险；包括 Anthropic、OpenAI 和微软在内的科技公司也支持这一转型。"
        ),
    },
    "The Finance Organization of the Future Needs AI Automation Through the Full Invoice-to-Pay Lifecycle": {
        "title_zh": "未来财务组织需要在「发票到付款」全流程实现 AI 自动化",
        "summary_zh": (
            "财务团队在发票处理与审批自动化方面已取得显著进展。尽管如此，在资金划转之前，"
            "宝贵的发票情报往往流失，使企业各系统彼此割裂，制约了 AI 驱动的财务自动化"
            "潜力。"
        ),
    },
    "Reframing reality": {
        "title_zh": "重构现实",
        "summary_zh": (
            "本文作者 Bo Moore 在自己的客厅里，以现实中根本不存在的机位完成了取景——"
            "图片由 Bo Moore / The Verge 提供。AI 生成的视频并不真实，但如果一段视频以"
            "真实镜头开场、向你展示真实人物，却用虚构的机位来呈现他们，你会作何感受？"
            "在 2026 年，这不再是假设。最新的视频工具可以利用现实世界拍摄的真实素材"
            "作为锚点，生成既不完全真实、也不完全是 AI 伪造的内容。如今，一个人只需用"
            "iPhone 在三脚架上拍一段自拍视频，丢进 AI 视频平台，就能生成多个机位甚至"
            "航拍镜头，而无需移动相机。"
        ),
    },
    "CircleCI Expands Smarter Testing to Reduce CI/CD Costs and Accelerate AI-Driven Development": {
        "title_zh": "CircleCI 扩展「智能测试」能力，降低 CI/CD 成本并加速 AI 驱动开发",
        "summary_zh": (
            "CircleCI 正在扩展其 Smarter Testing（智能测试）能力，帮助工程团队缩短 "
            "CI/CD 流水线耗时、降低计算成本——因为 AI 编码智能体带来的代码产出量正在增加。"
        ),
    },
    "Model Routing for AI Agents: Send Each Step to the Right LLM in Python": {
        "title_zh": "AI 智能体的模型路由：用 Python 将每一步交给合适的大模型",
        "summary_zh": (
            "在本文中，你将学习如何把 AI 智能体的每一步交给合适的模型：当廉价模型未能"
            "通过检查时升级到更强的模型，并衡量每项被接受任务的成本。"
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

    print(f"[fix] 回填 {fixed} 条人工定稿到 news.json；两覆盖表已更新", flush=True)
    if fixed != len(FIX):
        print(f"[fix] 警告：期望 {len(FIX)} 条，实际命中 {fixed} 条", flush=True)

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
