# -*- coding: utf-8 -*-
"""22:00 例行巡检质量修复：人工定稿 21 条 NLLB 机翻硬伤。

两类硬伤：
  1) 22:00 新增条目专名错译：MiniMax M4 -> 「微型 M4」、
     Vagueposting -> 「波浪邮件」；
  2) 19 条历史条目把专有名词 Anthropic 误译为「人类」（anthropic 词根义），
     导致「Anthropic 的 IPO / 模型 / 研究」被译成「人类的 IPO / 人类模型」，
     语义崩坏。重跑同一引擎无法修复，故写入人工覆盖表
     （JSON + 代码层同步），并直接回填 news.json，避免重启前线上仍显示机翻。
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
    "Minimax M4 ties Kimi K3.1 Pro as the top open Chinese AI model while cutting task costs by more than half": (
        "MiniMax M4 比肩 Kimi K3.1 Pro，成为顶尖的开放中国 AI 模型，同时将任务成本降低一半以上",
        "中国 AI 公司 MiniMax 发布了 M4——一款用于文本和图像的新型 AI 模型，在基准测试中比肩 Kimi K3.1 Pro，成本不到其一半，并且可在华为芯片上运行。",
        "475ea2fa5ab090f746da4fce85212223",
    ),
    "Vagueposting Is Fueling AI-Related Encryption Panic": (
        "含糊其辞的爆料正在助长与 AI 相关的加密恐慌",
        "经历了一周令人困惑的表态、误导性的猜测，以及科技界重要人物予人无益的沉默，你觉得对「加密已被攻破」的传言感到恐慌也情有可原——但事实并非如此。",
        "3b1a8e56082c7560e380c1b3042c1073",
    ),
    "Relax, Anthropic Probably Didn’t Break Encryption. But It Could Pose a Post-Quantum Threat": (
        "放心，Anthropic 大概没有攻破加密，但它可能构成后量子威胁",
        "尽管有末日论式的传言，Anthropic 即将发布的研究似乎影响的是可能支撑后量子密码学的系统，而非当今广泛使用的加密。",
        "b4816ca86c31fc06c0d0362d7291d30d",
    ),
    "Anthropic delays AI model training to address safety, \"self improvement\" concerns": (
        "Anthropic 推迟 AI 模型训练，以应对安全与「自我改进」担忧",
        "9 月，Anthropic 首席执行官达里奥·阿莫迪（Dario Amodei）坚称，AI 行业可能需要放慢前沿模型开发，以应对安全和「对齐」担忧。在今天早上的一篇后续博客文章中，阿莫迪详细阐述了这些想法，并解释了新宣布的将公司下一个模型预训练推迟六周的原因。阿莫迪表示，这次推迟（Anthropic 称将使该模型的训练周期从 11 月推迟到次年 1 月）并非针对任何具体的安全事件，而是一项「主动」举措，让公司有更多时间修复内部系统中新发现的安全问题、用内部开发的代码替换第三方依赖，并总体上达到「比以往更高的对齐与安全标准」。",
        "9f6621ea5066ce494651e99af155ce59",
    ),
    "$400B in Institutional Interest Has Anthropic Considering an IPO Raise": (
        "4000 亿美元机构需求促使 Anthropic 考虑扩大 IPO 募资规模",
        "CNBC 于 2026 年 11 月 18 日援引知情人士报道称，Anthropic 正考虑扩大首次公开募股规模，并权衡远高于每股 80 美元的定价。在 2026 年 11 月 17 日订单簿关闭后，机构需求约为 4000 亿美元，散户需求接近 1000 亿美元。这些订单只是购买意向，并非具有约束力的承诺。",
        "b8f06b3df1e0c164870976e5202eace6",
    ),
    "Anthropic Targets $84.6 Billion in Net IPO Proceeds at Midpoint": (
        "Anthropic 以中值计算目标 IPO 净募资 846 亿美元",
        "Anthropic, PBC 在 2026 年 11 月 17 日提交的 IPO 注册声明第三次修订中披露，在首次公开募股及同步私募完成后，亚马逊与谷歌 LLC 将分别持有其 14.7% 和 13.7% 的流通股。亚马逊将持有约 19.2 亿股 N 类股，谷歌约 17.9 亿股，分别占该类股份的 33.9% 和 31.6%。根据文件中的百分比计算，两者合计约占 Anthropic 流通股的 28.4%。该预测假设承销商不行使超额配售选择权，并已反映优先股与可转换票据的转换、首次公益发行以及限制性股票单位的结算。",
        "22cb52d7574f1f7ef3a58a29a4843516",
    ),
    "OPM’s IT Office Funds Anthropic Software Order Through Carahsoft": (
        "美国人事管理局 IT 办公室通过 Carahsoft 资助 Anthropic 软件订单",
        "联邦采购数据系统记录显示，美国总务管理局于 2026 年 11 月 16 日向 Carahsoft Technology Corp. 授予了一份价值 100 万美元的 Anthropic 软件交付订单，资金来自人事管理局首席信息官办公室。这份固定价格订单有效期至 2027 年 11 月 15 日。",
        "9d6221a20683657cf3430e5114298880",
    ),
    "Anthropic CFO Krishna Rao Prepares for His First IPO as Finance Chief": (
        "Anthropic 首席财务官克里希纳·拉奥首次以财务负责人身份筹备 IPO",
        "CNBC 于 2026 年 11 月 16 日报道称，Anthropic 首席财务官克里希纳·拉奥（Krishna Rao）正在主导这家 AI 公司预计登陆纳斯达克前的诸多融资与首次公开募股谈判。拉奥是 Anthropic 的首任 CFO，此前从未以这一身份带领公司上市。在 IPO 前，拉奥一直活跃于 Anthropic 的投资者推介活动，并于 2026 年 8 月主持了早期会议。",
        "10c14f7e193c42454f6226b4f9920747",
    ),
    "Anthropic Publishes Guidance for More Reliable AI Safety Evaluations": (
        "Anthropic 发布指南，提升 AI 安全评估的可靠性",
        "Anthropic 于 2026 年 11 月 13 日发布了关于更可靠的 AI 安全评估的建议，报告称其单轮 API 测试中每个近期模型的无害应答率均达到 94% 至 98%。这类趋于饱和的测试主要用作已知失效模式的回归检查；多轮评估则提供更多变化，能够捕捉对话过程中逐步发生的变化。",
        "cb7abaddfa9a95f8d91595b5032cb3d8",
    ),
    "OpenAI, Anthropic face new oversight as New York’s AI safety law takes effect": (
        "纽约 AI 安全法生效，OpenAI、Anthropic 面临新监管",
        "纽约州正准备执行其全面的 AI 安全法，要求 OpenAI 和 Anthropic 等主要开发商进行注册、披露安全实践并报告重大事件，否则将面临罚款。",
        "eb94be6281ea48201ee445eb0d2ef732",
    ),
    "Anthropic Announces Claude Meetings With a Google Meet Whiteboard Beta": (
        "Anthropic 推出 Claude Meetings，并发布 Google Meet 白板测试版",
        "Anthropic 于 2026 年 11 月 10 日宣布推出 Claude Meetings，描述了一项即将上线的功能：在通话中加入 Claude，以便在团队讨论时记录笔记并更新文档。另有帮助中心文档介绍了 Claude Meetings 面向团队与企业版用户的实时白板测试版，最初支持 Google Meet。",
        "261f28af382d6008733874f9bd9b321a",
    ),
    "Anthropic’s Fable 5.2 Pairs 1M-Token Context With Faster Output": (
        "Anthropic Fable 5.2：100 万 token 上下文搭配更快输出",
        "Anthropic 于 2026 年 11 月 9 日发布 Claude Fable 5.2 与 Claude Mythos 5.2——同一模型的两种配置，专为高难度技术工作设计。标准定价为每百万输入 token 8 美元、每百万输出 token 40 美元；Mythos 的直接访问权限仍仅限于经过审核的网络安全与生命科学用户。Anthropic 称，其输出生成速度比 Fable 5.1 和 Mythos 5.1 模型最高快 30%。",
        "255b6197058743c7f87a1daebfe92dd5",
    ),
    "Anthropic Reported to Buy Gas Turbines as AI Power Access Tightens": (
        "AI 电力获取趋紧，据报道 Anthropic 购买燃气轮机",
        "TechCrunch 于 2026 年 11 月 9 日报道称，Anthropic 正在购买价值 34 亿美元的卡特彼勒（Caterpillar）天然气发电机，总发电能力最高可达 1.7 吉瓦。这些设备最初由电力设备供应商 OnePWR Solutions 订购。OnePWR 约两年前下单，但未能获得融资完成采购。Anthropic 原计划从 OnePWR 手中购买这些发电机，最终却直接找到了制造商卡特彼勒。",
        "8037e387443832a20e81ab5310a3e5b3",
    ),
    "Why a new report on Anthropic automating AI development is alarming researchers": (
        "为何一份关于 Anthropic 用 AI 自动化开发 AI 的新报告令研究人员警惕",
        "Anthropic 首席执行官达里奥·阿莫迪（Dario Amodei）。摄影：Jason Henry/Bloomberg 供图/Getty Images。Anthropic 正在用 AI 构建更强大的 AI，而且效果似乎出奇地好：公司模型的改进速度约为一年前的两倍，几乎没有放缓迹象。这是 AI 安全研究组织 METR 周四发布的一份新报告的结论，该报告基于对公司内部长达 11 周的调查，作为评估其 AI 研究与开发的一部分。这项调查与另一项计划分开——后者在今夏一系列高调黑客事件后，为安全研究人员提供「类员工」的系统访问权限。",
        "d36485a6e1dbd817cadd8ab26757bbd7",
    ),
    "Anthropic Tests Claude Trading and Sabotage Detection in EVE": (
        "Anthropic 在 EVE 中测试 Claude 的交易与破坏行为检测能力",
        "Anthropic 于 2026 年 11 月 6 日发布 EVE 项目研究，显示 Claude 智能体能够在模拟的 EVE Online 市场中获利，而在 EVE Frontier 中，四智能体团队几乎从未发现被明确指示破坏其任务的队友。这项工作属于 2026 年 4 月至 7 月的 Anthropic Fellows 计划，并与 Fenris Creations 合作完成。",
        "90f4495d7c765278aa1304ef181cd276",
    ),
    "Anthropic Guest Essay Urges AI to Return Ranges of Scientific Models": (
        "Anthropic 客座文章呼吁 AI 返回科学模型的概率区间",
        "Anthropic 于 2026 年 11 月 6 日发表了一篇客座研究文章，「AI for Science」资助项目获得者 Jakob Macke、Daniel Gedon 和 Stefan Wahl 在文中主张，LLM 智能体应返回若干合理科学模型的加权分布，而非单一的最佳拟合模型。作者来自 ELLIS 研究所图宾根分部与图宾根大学。文章的核心区别在于「复现观测」与「理解系统」之间的差异。",
        "bfcb9a90ef7e758e069782f4fc718a06",
    ),
    "METR finds Anthropic may have crossed its own AI acceleration warning threshold back in July": (
        "METR 发现 Anthropic 可能早在 7 月就已越过自身的 AI 加速预警阈值",
        "非营利组织 METR 花了 11 周审计 Anthropic 的内部研究数据，结论是模型开发速度大约翻了一番，其中约 80% 的加速来自 AI 辅助研究。不过，Anthropic 删去了信息量最大的证据，这意味着公众不得不「远远超出理想程度」地依赖 METR 的判断。公司内部也有持怀疑态度的人。",
        "5c97845dd96a2a1b000b57ccad943ace",
    ),
    "METR Estimates Anthropic’s Model Capability Growth Has Nearly Doubled": (
        "METR 估计 Anthropic 的模型能力提升速度几乎翻倍",
        "METR 于 2026 年 11 月 5 日发布独立评估，判断 Anthropic 在界定清晰的任务上提升模型能力的速度可能约为此前两倍，且 AI 的使用可能解释了当前大部分加速。这些结论存在较大不确定性，且删节内容掩盖了大部分支持证据。",
        "47b33efa6cb1150a423ba2871f829925",
    ),
    "Anthropic reverses course and pays for news content for the first time": (
        "Anthropic 改变立场，首次为新闻内容付费",
        "在美国中期选举前夕，Anthropic 与一家新闻出版商签署了首份许可协议。",
        "af0a620e936116418e451cd1be076853",
    ),
    "Anthropic loses product lead Catherine Wu behind Claude Code to OpenAI": (
        "Claude Code 产品负责人凯瑟琳·吴离职，Anthropic 人才流向 OpenAI",
        "Claude Code 的创始产品负责人凯瑟琳·吴（Catherine Wu）将离开 Anthropic 加盟 OpenAI，负责「核心产品」的产品管理，并与 Codex 负责人 Thibault Sottiaux 直接合作。她是短短两周内第三位离开 Anthropic Claude Code 团队的成员。",
        "56825c3025e411b2a17ce0903cc909b1",
    ),
    "Anthropic Uses Claude to Show Bacterial and Phage Proteins Form Vaults": (
        "Anthropic 借助 Claude 展示细菌与噬菌体蛋白可组装成「穹窿体」",
        "Anthropic 于 2026 年 11 月 4 日公布了研究结果：主要穹窿蛋白（major vault protein）在原核生物与噬菌体中的同源蛋白，在大肠杆菌中表达时可自组装成穹窿颗粒。Claude 帮助团队以 3.2 埃的标称分辨率解析了一种噬菌体来源的壳层结构。穹窿体是大型中空蛋白壳，其生物学功能至今仍未被探明。",
        "32a715dd336e5a9ec72cbb1b17d650ad",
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
            print("[fix2200] 警告：id %s 未匹配或标题不一致：%s" % (tid, en[:50]))
        print("[fix2200] %s -> 回填" % en[:55])

    # 落盘前备份
    tag = datetime.now().strftime("%H%M")
    shutil.copy(DATA, DATA + ".bak." + tag + "patrol1205")

    for path, obj in ((T_JSON, titles), (S_JSON, summaries), (DATA, data)):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    print("[fix2200] 定稿 %d 条回填 news.json，覆盖表标题 %d / 摘要 %d"
          % (changed, len(titles), len(summaries)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
