# -*- coding: utf-8 -*-
"""20:00 例行巡检质量修复：人工定稿 9 条 NLLB 机翻硬伤。

NLLB-200 对专有名词（Tencent→讯、Meta→资讯、Dots→点）和部分技术词
（multimodal→多动车型、frontier→边境、matting→测量）存在系统性误译，
重跑同一引擎无法修复，故写入人工覆盖表（JSON + 代码层同步）。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FIXES = {
    "Accenture to Acquire IAV Majority Stake for AI Engineering": (
        "埃森哲拟收购 IAV 多数股权，强化 AI 工程能力",
        "埃森哲于 2026 年 11 月 30 日宣布，将收购工程公司 IAV 70% 的多数股权，"
        "并主导与大众集团（Volkswagen Group）的合资企业，以扩大 AI 驱动的产品开发。"
        "大众将保留 30% 股权，IAV 也在寻求汽车行业之外的客户。IAV GmbH 是一家总部"
        "位于德国的国际技术解决方案提供商，大众汽车集团目前是其最大股东。",
    ),
    "Dots Raises $7M in Seed and Debt Financing to Expand IT Logistics": (
        "Dots 完成 700 万美元种子轮与债务融资，用于扩展 IT 物流业务",
        "Dots 于 2026 年 11 月 30 日宣布，已通过种子投资与债务融资筹集 700 万美元，"
        "用于扩展其 IT 物流平台并开发智能体 AI 能力。Tzalir Momentum 领投种子轮，"
        "GlobalDots Opportunity Fund 参投，IBI 提供债务融资。这笔资金将用于进一步"
        "推进平台自动化、商业扩张以及 Dots 全球物流网络的建设。",
    ),
    "Meta Infrastructure Chief Santosh Janardhan to Depart in 2027": (
        "Meta 基础设施主管桑托什·贾纳德汉将于 2027 年离职",
        "据 CNBC 2026 年 11 月 11 日报道，彭博社首先披露，Meta 基础设施主管桑托什·"
        "贾纳德汉（Santosh Janardhan）将于 2027 年离职，CNBC 称已获得贾纳德汉的内部"
        "备忘录。前亚马逊云科技（AWS）高级副总裁 David Brown 将接任贾纳德汉，后者"
        "同时担任 Meta 工程联合负责人。贾纳德汉自 2009 年起在 Meta 工作。",
    ),
    "Tencent Launches Hy4 Flash as a Lower-Cost Multimodal Model": (
        "腾讯推出 Hy4 Flash，定位低成本多模态模型",
        "腾讯于 2026 年 11 月 16 日推出 Hy4 Flash——一款原生多模态模型，拥有 100 万 "
        "token 上下文窗口，API 价格远低于完整版 Hy4，面向日常生产力场景。腾讯云价目表"
        "显示，Hy4 Flash 每百万输入 token 收费 0.070 美元、每百万输出 token 收费 0.281 "
        "美元，而完整版 Hy4 分别为 0.834 美元和 2.501 美元；缓存输入为每百万 token "
        "0.003 美元，Hy4 则为 0.042 美元。按此价目计算，输入与输出 token 价格分别低约 "
        "92% 和 89%。",
    ),
    "Tencent's AI chief says AI bioweapons are coming, but closing off models isn't the answer": (
        "腾讯 AI 负责人：AI 生物武器将至，但封闭模型并非答案",
        "腾讯首席 AI 科学家 Vinces Yao Shunyu 警告称，AI 很快将能够研制生物武器，"
        "并主张在开放与封闭模型之间寻找中间路线。开源系统的安全过滤器可通过「消融」"
        "（abliteration）轻易去除，而 Anthropic 的 Claude 等封闭模型又往往拦截过度。"
        "对于即将推出的开放权重模型 Hy4，腾讯选择直接从训练数据中过滤危险的黑客知识。",
    ),
    "Tencent releases Hy4 with vision and computer use, claims second place among Chinese AI models": (
        "腾讯发布 Hy4，支持视觉与计算机操作，称在中国 AI 模型中排名第二",
        "腾讯发布了 Hy4，这是其首个能够理解图像并可自主操作软件的多模态语言模型。"
        "在 Artificial Analysis 智能指数上，Hy4 得分 35 分，表现稳健但落后于 Kimi "
        "K3.1 Pro。据腾讯自己称，在高难度数学和复杂图像分析任务上，Hy4 仍明显落后于"
        "最优秀的商业模型。",
    ),
    "Tencent releases Hy4, powerful frontier LLM introducing visual understanding and computer use": (
        "腾讯发布 Hy4：强大的前沿大模型，引入视觉理解与计算机操作能力",
        "腾讯控股有限公司今日推出 Hy4，这是一款新型大语言模型，首次加入计算机操作"
        "能力，通过先进的视觉理解、推理与工具调用，实现长周期的智能体任务表现。",
    ),
    "Leidos Unveils HeadWay Dispatch for Cross-Vendor AI Agent Control": (
        "Leidos 推出 HeadWay Dispatch，实现跨厂商 AI 智能体管控",
        "Leidos 于 2026 年 11 月 4 日推出 HeadWay Dispatch——一个治理平台，用于监管"
        "来自不同供应商的 AI 智能体，设定其自主权限边界，并留存防篡改的决策记录。"
        "该平台面向智能体横跨多个供应商与系统的组织。",
    ),
    "Tencent Releases Full Hy4 Model With Vision and Computer Use": (
        "腾讯发布完整版 Hy4，支持视觉与计算机操作",
        "腾讯于 2026 年 11 月 4 日宣布 Hy4 完整版发布，新增视觉与计算机操作能力，"
        "并通过托管 API 及腾讯产品提供该模型。模型权重与完整的系统卡计划稍后发布。"
        "相比之下，早期的 Hy4 预览版于 2026 年 8 月发布时即已开源。",
    ),
    "Tencent WeVisOne-VL Unifies Detection, OCR, Segmentation and Matting": (
        "腾讯 WeVisOne-VL 统一检测、OCR、分割与抠图",
        "腾讯微信视觉团队发布了开放视觉语言模型 WeVisOne-VL，提供 2B 与 4B 两种"
        "规模。WeVisOne-VL 在一个模型中统一处理检测、指代表达、计数、定位、OCR、"
        "分割与 alpha 抠图。像素输出来自一个 960 万参数的解码器，因此无需单独的 "
        "SAM；当查询对象不存在时，模型会回答「None」。对开发者而言，它可以用一个"
        "模型替代检测器、OCR 引擎与分割器。要点：Hugging Face 上提供 2B（24.4 亿"
        "参数）与 4B（48.3 亿参数）版本，另有 960 万参数像素解码器；训练上下文最长 "
        "8192 token，部署时上下文长度未披露；可通过 BF16 的 transformers 或 vLLM "
        "在单张 GPU 上运行，软件包还列出 NPU 与 CPU 设备；显存需求未披露；社区 GGUF "
        "版本已在 6GB 的 RTX 2060 上运行对象级任务。",
    ),
}


def main():
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_JSON, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    items = {it.get("id"): it for it in data.get("items", [])}
    fixed = 0
    for en, (zh_t, zh_s) in FIXES.items():
        if en not in titles or titles[en] != zh_t:
            titles[en] = zh_t
            fixed += 1
        if en not in summaries or summaries[en] != zh_s:
            summaries[en] = zh_s
        # 直接回填到数据文件，避免重启前线上仍显示机翻译文
        for it in data.get("items", []):
            if (it.get("title") or "").strip() == en:
                it["title_zh"] = zh_t
                it["summary_zh"] = zh_s
                it["translated"] = True
                it["method"] = "nllb+manual"

    for path, obj in ((T_JSON, titles), (S_JSON, summaries), (DATA, data)):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    print("[fix2000] 定稿标题 %d 条，覆盖表标题 %d 条 / 摘要 %d 条"
          % (fixed, len(titles), len(summaries)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
