# -*- coding: utf-8 -*-
"""00:00 例行巡检定点人工定稿：本轮补抓 11 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过 23:00 整点调度；00:00 巡检触发 /api/refresh 补抓
11 条（22:08~23:53 时段，总数 3001->3013）。引擎就绪后已用 NLLB
回填译文，但专名误译与机翻腔严重（Stack Overflow→"堆过流"、Suno→
"苏诺"、audio fidelity→"音频忠诚度"、Daimon→"戴蒙"、prompt drift→
"快速漂移"、Meta 扫描图书条目断尾等），遂按英文原文人工定稿，
写入 news.json、两覆盖表与代码层 manual_overrides.py。

11 条均无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Some Hackers Are Stealing Data Now to Unlock It Later. Companies Are Rethinking How to Keep It Safe": {
        "title_zh": "黑客如今先窃取数据、日后再解密解锁，企业正重新思考如何保障数据安全",
        "summary_zh": "当一项新技术出现时，总会带来一系列新问题。我们常试图用旧方案生搬硬套，但很快就会发现问题并不契合，于是不得不为这些新问题制定一套全新规则。AI 领域的网络安全是最紧迫的例子之一。多年来，保护内部数据的方式一直类似于守护一座城堡。",
    },
    "Hundreds of Millions of Yuan Flow to Daimon Robotics in Strategic Round": {
        "title_zh": "数亿元人民币注入 Daimon Robotics 战略融资轮",
        "summary_zh": "Daimon Robotics 在一轮战略融资中筹集了数亿元人民币，用于开发基于触觉的机器人交互模型、构建物理 AI 数据基础设施并拓展海外市场。这家总部位于深圳的公司于 2026 年 12 月 14 日宣布近期完成融资，并计划搭建一个新的物理交互模型与精密机器人操控框架。",
    },
    "How Meta's secret AI book project made scanners the next hardware casualty after GPUs and memory": {
        "title_zh": "Meta 的秘密 AI 图书项目如何让扫描仪成为继 GPU 与内存之后的下一个硬件「牺牲品」",
        "summary_zh": "Meta 曾一度买下全球扫描仪货源，用于一个秘密的 AI 图书项目，尤其看重 STEM 教材。",
    },
    "Stag Raises $10.2M to Simulate Infrastructure Changes Before Deployment": {
        "title_zh": "Stag 融资 1020 万美元，在部署前模拟基础设施变更",
        "summary_zh": "Stag 表示，其模拟技术可以在工程师或 AI 编码智能体部署前，显示拟议的基础设施变更可能会中断哪些服务。",
    },
    "South Korea launches free, government-backed AI service to rival ChatGPT": {
        "title_zh": "韩国推出政府支持的免费 AI 服务，对标 ChatGPT",
        "summary_zh": "韩国正推出一项政府支持的免费 AI 服务，作为 ChatGPT 等国外服务的替代方案。",
    },
    "Stack Overflow’s boss insists it isn’t dying": {
        "title_zh": "Stack Overflow 掌门人坚称平台并未走向没落",
        "summary_zh": "今天我对话 Stack Overflow CEO Prashanth Chandrasekar。这是 Prasanth 第三次做客节目，可以说，我们关于「Stack Overflow 是什么、为谁服务」的每次讨论都大不相同。原因在于 AI：智能体如今编写了大量代码，而 Stack Overflow 最初是一个人们分享编程问题与答案的社区，如今这只是业务的一部分。Stack Overflow 正全面开发企业软件与 AI，包括一个完全为智能体打造的全新网站。",
    },
    "Blocking AI from cryptography research could backfire on cybersecurity, expert argues": {
        "title_zh": "专家称，限制 AI 参与密码学研究或对网络安全适得其反",
        "summary_zh": "在 AI 驱动的攻击针对广泛使用的加密手段曝光后，OpenAI 与 Anthropic 在美国国家安全局的压力下，正屏蔽其模型中的密码学相关功能。密码学家 Paul Grubbs 警告称，这些过滤措施也会影响合法研究，并让政府机构获得危险的知识优势。在他看来，这标志着新一轮「加密战争」的开端。",
    },
    "Publishers say Meta planned book-scanning operation to train AI on millions of titles": {
        "title_zh": "出版商称 Meta 曾计划扫描数百万册图书以训练 AI",
        "summary_zh": "据 Politico 报道，Meta 曾计划购买数百万册实体书并通过工业扫描仪处理，以此规避训练 AI 模型时的盗版问题——这一过程可能将书毁坏。版权诉讼中披露的内部文件显示，这项名为「Vellum 项目」的行动曾计划在数月内购买并扫描多达 2000 万本书。",
    },
    "AI Agents Guide Robot to Paint With More Dynamic Brushstrokes": {
        "title_zh": "AI 智能体引导机器人以更富动态的笔触作画",
        "summary_zh": "本文是与 IEEE Xplore 合作的独家「IEEE 期刊观察」系列文章。文森特·梵高的《星月夜》之所以长期吸引全球观众，很大程度上要归功于画家在画布上运用的动态笔触。长长的旋转笔触构成了标志性的天空，短促的节奏笔触带来舞动般的生命力。在近期一项研究中，研究人员创建了一套 AI 导航的机器人系统，旨在更好地复现类似人类艺术家的动态笔触。包括专业艺术家在内的数十人评估后一致认为：这套新系统优于研究中所评估的所有其他 AI 指导方法。结果于 9 月 16 日发表在《IEEE/ASME 汇刊》上。",
    },
    "Eddie Washington, Operating Partner at Touring Capital – Interview Series": {
        "title_zh": "Touring Capital 运营合伙人 Eddie Washington——访谈系列",
        "summary_zh": "Eddie Washington 是 Touring Capital 的运营合伙人，专注人才与创始人社区事务。他拥有 14 年为早期初创公司招聘的经验，包括在 Coast 从种子轮到 B 轮搭建人才团队。在 Touring，他致力于创始人尽调、领导者招聘，并在创始人构建和扩展公司时为他们牵线搭桥。",
    },
    "Suno Rolls Out V6.1 to Address Audio Fidelity and Prompt Drift": {
        "title_zh": "Suno 推出 V6.1，改善音频保真度与提示词漂移",
        "summary_zh": "Suno 正面向订阅用户推出 v6.1，称这一音乐生成模型能带来更清晰的人声，在更长的歌曲中更稳定地保持音质，并更贴合创意指令。2026 年 12 月 14 日的公告还推出 v6.1-wild 变体，它刻意以部分可预测性换取更宽泛的旋律表现。",
    },
    "Meta Planned to Buy and Scan Up to 20 Million Books for AI Training": {
        "title_zh": "Meta 曾计划购买并扫描多达 2000 万册图书用于 AI 训练",
        "summary_zh": "据 POLITICO 于 2026 年 12 月 14 日援引版权诉讼内部文件报道（The Verge 转载），Meta 曾计划在数月内购买并扫描多达 2000 万册实体书用于 AI 训练。这项名为「Vellum 项目」的行动，是作者诉讼中一项明显的违法理论，与盗版下载指控分开——因为购买实体副本本身并不决定 Meta 能否合法复制它。",
    },
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def main():
    news = load(NEWS)
    tov = load(TITLE_OV)
    sov = load(SUMMARY_OV)
    items = news["items"] if isinstance(news, dict) else news

    hit = 0
    for it in items:
        en = it.get("title", "")
        if en in POLISH:
            it["title_zh"] = POLISH[en]["title_zh"]
            it["summary_zh"] = POLISH[en]["summary_zh"]
            it["translated"] = True
            it["method"] = "manual"
            hit += 1
    for en, v in POLISH.items():
        tov[en] = v["title_zh"]
        sov[en] = v["summary_zh"]

    dump(NEWS, news)
    dump(TITLE_OV, tov)
    dump(SUMMARY_OV, sov)
    print(f"人工定稿回填完成：{hit} 条资讯，{len(POLISH)} 条覆盖表")
    for en, v in POLISH.items():
        print("  -", v["title_zh"])


if __name__ == "__main__":
    main()
