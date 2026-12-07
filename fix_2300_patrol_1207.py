# -*- coding: utf-8 -*-
"""2026-12-07 23:00 例行巡检：本轮后台抓取新增 15 条，NLLB 机翻硬伤人工定稿。

修复重点：LLM-Based Ad Stack 未译、管弦仪/阴影AI/核心Web/冥王星/银fort/科赫等误译、
Meta Makes Muse 标题结构错乱、语音索赔句不通、Tidal 误译为「潮」等。
流程：回填 news.json + JSON 覆盖表，再经 scripts/regen_overrides.py 固化为代码层。
"""
import json
import os
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "OpenAI Builds LLM-Based Ad Stack for ChatGPT, Reaching $1B Revenue Run Rate":
        "OpenAI 为 ChatGPT 构建基于大模型的广告技术栈，年化收入运行率达 10 亿美元",
    "Exclusive: Dashlane adds shadow AI detection as Omnix AI Advisor reaches general availability":
        "独家：Dashlane 新增影子 AI 检测，Omnix AI Advisor 正式全面可用",
    "Meta Makes Muse AI Agent Available Across the European Union":
        "Meta 在欧盟全面推出 Muse AI 智能体",
    "Dashlane Launches AI Advisor With Browser-Based Shadow AI Oversight":
        "Dashlane 推出 AI 顾问，支持基于浏览器的影子 AI 监管",
    "IBM Research Estimates Compute Gains From Dynamic Short Convolutions":
        "IBM 研究估算动态短卷积带来的算力收益",
    "Kora Security Raises $20M to Bring Applied AI to Security Teams":
        "Kora Security 融资 2000 万美元，将应用 AI 引入安全团队",
    "Voice And Chat Claims Intake Runs Around The Clock With Concierge":
        "Concierge 让语音与聊天理赔受理全天候运转",
    "CoreWeave Prices $3B Equity Offering to Fund AI Backlog Through 2027":
        "CoreWeave 定价 30 亿美元股权发行，为直至 2027 年的 AI 订单储备提供资金",
    "Pluto Security Finds Tool Misuse Leads Its AI Agent Risk Flags":
        "Pluto Security 发现：工具滥用是其 AI 智能体风险标记的主要来源",
    "Silverfort Lab Study Puts the Focus on Stopping AI-Driven Intrusions":
        "Silverfort 实验室研究聚焦如何阻止 AI 驱动的入侵",
    "AI Startups in 2027: Tiny Teams Will Build Bigger Businesses and Hit New Limits":
        "2027 年 AI 初创公司：精干团队将打造更大业务，也会触及新极限",
    "Cohere Releases Open-Weight Transcribe 2 Models With Word Timestamps":
        "Cohere 发布开放权重 Transcribe 2 模型，支持词级时间戳",
    "Tesla, SpaceX call off merger over disagreements on valuation":
        "特斯拉与 SpaceX 因估值分歧取消合并",
    "Cohere updates its open-source transcription model, launches a nano version":
        "Cohere 更新开源转录模型，推出 nano 版本",
    "Tidal is getting rid of 29 million AI songs nobody asked for":
        "Tidal 将清除 2900 万首无人问津的 AI 歌曲",
}

SUMMARY_FIX = {
    "OpenAI Builds LLM-Based Ad Stack for ChatGPT, Reaching $1B Revenue Run Rate":
        "OpenAI 详细介绍了 ChatGPT 广告体系，其由定制的大模型编排器、语义检索和独立的拍卖服务组成，可依据对话情境挑选广告。该架构将广告投放与回答生成相分离，使 ChatGPT 在广告服务不可用或响应缓慢时仍能独立给出答案。该平台在不到 200 天的时间里实现了 10 亿美元的年化收入运行率。",
    "Exclusive: Dashlane adds shadow AI detection as Omnix AI Advisor reaches general availability":
        "凭证安全公司 Dashlane Inc. 今日宣布 Omnix AI Advisor 正式全面可用，这是其 Omnix 平台中的人工智能助手，管理员可用通俗语言询问凭证风险情况。",
    "Meta Makes Muse AI Agent Available Across the European Union":
        "Meta 于 2026 年 12 月 7 日宣布，其 Muse 个人 AI 智能体已面向欧盟 18 岁及以上用户开放。此次上线提供的软件可在 iOS、Android 和 muse.ai 上规划并执行多步骤任务，也可通过 WhatsApp 进行对话。Muse 在大多数用途下免费，额外用量可选订阅方案。Meta 表示，未来数月将支持其 AI 眼镜。",
    "Dashlane Launches AI Advisor With Browser-Based Shadow AI Oversight":
        "Dashlane 于 2026 年 12 月 7 日将 AI Advisor 推向全面可用，为 Omnix 管理员提供对话式手段，调查凭证风险与影子 AI——即员工使用雇主并不知情的人工智能工具。该助手包含在 Omnix Enterprise 和 Omnix Credential Protection 中，不额外收费；它可将发现结果与员工消息关联，并检查已识别风险是否下降。",
    "IBM Research Estimates Compute Gains From Dynamic Short Convolutions":
        "IBM 研究于 2026 年 12 月 7 日提出动态短卷积，这是对 Transformer 的一种轻量级补充，可让每个词元改变其混合邻近位置信息的方式。作者拟合的缩放定律表明，在相同损失下，其训练算力低于标准 Transformer；不过估算优势最大的配置也伴随最重的吞吐量代价。",
    "Kora Security Raises $20M to Bring Applied AI to Security Teams":
        "Kora Security 于 2026 年 12 月 7 日宣布获得 2000 万美元融资，用于将应用 AI 引入企业安全团队。该公司将前置部署的 AI 工程师（与客户团队并肩工作）同智能体编排器及评估基础设施相结合，以构建、运行并维护定制的安全工作流。Kora 的投资方包括 Team8、Striker Venture Partners、NETZ、Squared Circle Ventures、TTP 和 Alumni Ventures。",
    "Voice And Chat Claims Intake Runs Around The Clock With Concierge":
        "Guidewire 于 2026 年 12 月 7 日推出 Concierge，这是一系列 AI 智能体，可让投保人通过语音或聊天以 35 种语言提交车险和房主险理赔。这些智能体全天候处理首次损失通知（FNOL，即理赔的初始报告），并为理赔团队提供文字记录和格式一致的细节，用于分流和准备金设定。",
    "CoreWeave Prices $3B Equity Offering to Fund AI Backlog Through 2027":
        "CoreWeave 于 2026 年 12 月 7 日宣布一项融资方案，核心为定价 30 亿美元的股权发行、预期的客户预付款，以及另行定价的 43 亿美元定期贷款额度，以覆盖其截至 2027 年现有 AI 云订单储备所需的剩余母公司层面资本。",
    "Pluto Security Finds Tool Misuse Leads Its AI Agent Risk Flags":
        "Pluto Security 的报告发现，滥用合法工具占其所监控 AI 对话中标记出的风险结果的 55%。",
    "Silverfort Lab Study Puts the Focus on Stopping AI-Driven Intrusions":
        "Silverfort 的受控 AI 安全演练表明，检测可疑活动与限制访问是两项截然不同的工作。",
    "AI Startups in 2027: Tiny Teams Will Build Bigger Businesses and Hit New Limits":
        "第一个客户在创始人熟睡时注册。产品跑通、款项到账，公司突然显得比打造它的人更为庞大。随后客户提出集成需求、安全审查，以及跨时区支持。规模化以不止一种形式到来。AI 赋予精干团队非凡的能力。",
    "Cohere Releases Open-Weight Transcribe 2 Models With Word Timestamps":
        "Cohere 于 2026 年 12 月 7 日发布 Transcribe 2 和 Transcribe 2 Nano 两款开放权重自动语音识别模型，覆盖 14 种语言。两者均新增词级时间戳、自动口语检测，以及逐字或整洁输出模式，使单一模型既能生成转录文本，又能在音频中定位每个词。Transcribe 2 拥有 20 亿参数，Nano 为 4.5 亿并具备相同功能集。两者均采用 Apache 2.0 许可，可在设备端或用户云环境中运行；Cohere 还提供 API 与专属 Model Vault 推理服务，面向 North 和 Compass 客户开放。",
    "Tesla, SpaceX call off merger over disagreements on valuation":
        "特斯拉表示，同时正在解散为处理该合并而成立的专门委员会。",
    "Cohere updates its open-source transcription model, launches a nano version":
        "Cohere 的转录模型具备整洁语音模式，适合听写场景。",
    "Tidal is getting rid of 29 million AI songs nobody asked for":
        "我就遇到过这样的事——我无意中听了 AI 音乐。最近一次随机播放时，我让 YouTube Music 的算法挑选歌曲，直到一首舞曲以诡异的重复旋律传入耳中；听上去就是有点不对劲。当我看到那 ChatGPT 风格的封面图时，怀疑得到了证实：我竟不知不觉跟着 AI 垃圾音乐一起嗨。有这种经历的并非只有我，AI 音乐正日益渗透到每一个流媒体服务。无论是合成的舞厅节拍，还是像 BannedVinylCollection 的《Make Love to My Shitter》那样夸张的恶搞，你都可能在流媒体应用里不期而遇 AI 音乐。Tidal 已经受够了。自 12 月 9 日起，Tidal 将移除平台判定为可能 100% 由 AI 生成的所有歌曲，预计约 2900 万首曲目将从该流媒体服务中被清除。",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            it["method"] = "manual_patrol_2300_1207"
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("news.json 回填定稿 %d 条" % applied)

    # 固化到代码层覆盖表，防止重启/重译冲掉
    regen = os.path.join(BASE, "scripts", "regen_overrides.py")
    if os.path.exists(regen):
        r = subprocess.run(["python3", regen], cwd=BASE,
                           capture_output=True, text=True)
        print("regen_overrides:", r.stdout.strip()[-300:], r.stderr.strip()[-200:])


if __name__ == "__main__":
    main()
