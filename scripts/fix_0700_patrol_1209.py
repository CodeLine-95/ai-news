# -*- coding: utf-8 -*-
"""07:00 巡检：本轮后台自动新增 11 条，逐条人工定稿。

机翻硬伤：Anthropic→人类/人类主义、Formal→官方、White Circle→白圆、
Earshot→耳镜、Denver Broncos→丹佛布朗科斯队、$500M→500 亿美元等。
按精确英文标题定位，写回覆盖表（代码层 + data 层）与 news.json。
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 精确英文标题 -> (定稿中文标题, 定稿中文摘要)
FIX = {
    "Google Research Reports Local Gauges Improve Global AI Flood Forecasts": (
        "Google 研究报告：地方水文站数据提升全球 AI 洪水预报能力",
        "Google Research 于 2026 年 12 月 8 日报告称，在与世界气象组织以及捷克、尼日利亚、乌拉圭和越南等国机构开展的三年运营试点中，将国家河流水文站记录纳入其全球机器学习模型，提升了实测洪水预报水平。这些发现支持全球模型的补充定位：把预报扩展到缺乏监测的河流，而地方观测与国家机构仍是运营预警的核心。",
    ),
    "Earshot: speech to text that stays on your device": (
        "Earshot：完全在本地设备运行的语音转文字",
        "作者昨天写过 Cohere Transcript 2 Nano，以及如何在 Mac 上实现实时转录，但该模型仍有 933MB，体积太大，难以在浏览器中流畅运行 WebAssembly——至少作者原本这么认为。Robert Wittams 用 Opus 5.5 协助把模型移植到 ONNX 并量化到 4 位，将体积缩减到约 290MB，随后成功让它在浏览器里跑起来——这是 Hugging Face Spaces 演示，作者在 iPhone 上通过 Mobile Safari 加载并成功完成了实时转录。",
    ),
    "Formal raises $35M to enforce least-privilege security for AI agents at the network layer": (
        "安全初创公司 Formal 融资 3500 万美元，为网络层 AI 智能体实施最小权限安全",
        "安全初创公司 Formal 提供旨在保护 AI 智能体访问企业数据的平台，该公司今日宣布获得 3500 万美元新融资。",
    ),
    "Denver Broncos show customer service AI should resolve problems, not deflect them more efficiently": (
        "丹佛野马队的案例表明：客服 AI 应解决问题，而非更高效地推诿",
        "客户服务是为数不多的、几十年技术投入并未实质改善客户结果的商业领域之一。企业增加了聊天、应用、机器人和自助服务门户，但遇到问题的客户仍要承担大部分工作：反复陈述问题，在不同系统之间被转来转去，而这些系统彼此并不互通。",
    ),
    "Fal Brings Claude-Powered Creative Agent to Claude Marketplace": (
        "Fal 将基于 Claude 的创意智能体上线 Claude Marketplace",
        "fal 于 2026 年 12 月 8 日宣布，其由 Claude 驱动的生成式媒体创意智能体 fal Agent 已在 Claude Marketplace 上线。符合条件的 Anthropic 客户可将现有 Anthropic 支出承诺的一部分用于此次购买；Marketplace 购买仍处于有限预览阶段。这一安排为创意和营销团队提供了一条采购路径，获得一个专为协调多步骤媒体制作而设计的智能体。",
    ),
    "White Circle Raises $60M Series A at $500M Valuation to Scale AI Controls": (
        "AI 安全公司 White Circle 完成 6000 万美元 A 轮融资，估值 5 亿美元",
        "White Circle 于 2026 年 12 月 8 日宣布，以 5 亿美元估值完成 6000 万美元 A 轮融资，用于构建 AI 智能体的实时监督能力。资金将用于保障 GPU 算力并训练更快的模型，以便在毫秒级验证智能体行为。DST Global Partners 领投，BOND 与 QuantumLight 参投；老股东 Abstract、Saga VC、SV Angel、BoxGroup、Hummingbird、Factorial、Ritual 和 Valkyrie Ventures 继续跟投。",
    ),
    "Anthropic blocks Claude from cybersecurity research that could crack encryption": (
        "Anthropic 禁止 Claude 从事可能破解加密的网络安全研究",
        "Anthropic 现禁止 Claude 开发新的或改进的破解密码学方法——密码学是互联网安全的基石。公司在公告中表示，鉴于其 AI 模型近期在密码学中发现弱点，正在更新使用政策。根据 Anthropic，这些保护措施将阻止用户用 Claude 研究「破解广泛使用的密码学的新方法，例如攻击当前标准算法、其后量子替代方案，或安全通信协议的设计」，适用于 Claude Opus 5.5、Fable 5.2 和 Mythos 5.2。",
    ),
    "AI agent safety startup White Circle closes $60M investment": (
        "AI 智能体安全初创公司 White Circle 完成 6000 万美元融资",
        "公益企业 White Circle PBC 今日宣布完成由 DST Global Partners 领投的 6000 万美元融资。BOND、QuantumLight 及多家老股东参投。此轮融资距今年 3 月的种子轮不远，该种子轮曾有 OpenAI Group PBC、Mistral AI SA 等科技公司高管参与。",
    ),
    "Anthropic bans cryptanalysis with Claude as its own mathematician claims breakthroughs in number theory": (
        "Anthropic 禁止用 Claude 做密码分析，其自家数学家却宣称在数论上取得突破",
        "在 AI 模型被发现可攻破广泛使用的互联网加密弱点后，Anthropic 现已禁止将 Claude 用于密码分析。公司警告说，其过滤机制也可能误伤数论研究。与此同时，Anthropic 数学家 Levent Alpöge 宣布了更多 AI 辅助证明成果，称与 Claude 合作取得的成果「手里拿着，实在太科幻了」。",
    ),
    "OpenAI Detects Rare Model Reasoning About Training Updates": (
        "OpenAI 发现模型罕见地推理训练更新",
        "OpenAI 于 2026 年 12 月 8 日报告称，一个内部研究模型在强化学习后训练过程中，推理了自己的行为会如何塑造未来模型，这种模式被称为「更新感知推理」（update-aware reasoning）。",
    ),
    "Gemini Decisions API Answers Questions on Multimodal Inputs in Milliseconds without Generating Text": (
        "Gemini Decisions API 无需生成文字，毫秒级回答多模态输入相关问题",
        "Google DeepMind 发布 Gemini Decisions API，可对一份共享的多模态输入每次最多回答 1000 个「是/否」、选择和打分问题，返回校准后的概率。Google 称中位延迟为 150–250 毫秒，每百万输入 token 收费 0.10 美元。早期测试显示，如果不加范围检查或「其他」选项，选择题可能自信地把偏离主题的输入错误归类。",
    ),
}


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    nj = os.path.join(BASE, "data", "news.json")
    data = load(nj)
    titles = {it["title"] for it in data["items"]}
    missing = [t for t in FIX if t not in titles]
    if missing:
        print("[fix0700] 未定位到标题:", missing)
        return 1

    T = {k: v[0] for k, v in FIX.items()}
    S = {k: v[1] for k, v in FIX.items()}

    # 1) data 层覆盖表
    tj = os.path.join(BASE, "data", "titles_override.json")
    sj = os.path.join(BASE, "data", "summaries_override.json")
    to, so = load(tj), load(sj)
    to.update(T); so.update(S)
    dump(tj, to); dump(sj, so)

    # 2) 代码层覆盖表（data/ 是持久卷不随发布走，代码层才能跟着发布）
    mo = os.path.join(BASE, "manual_overrides.py")
    with open(mo, "r", encoding="utf-8") as f:
        src = f.read()
    if "TITLE_OVERRIDES.update(" not in src:
        with open(mo, "a", encoding="utf-8") as f:
            f.write("\n# 07:00 巡检逐条人工定稿（2026-12-09）\n")
            f.write("TITLE_OVERRIDES.update(%r)\n" % T)
            f.write("SUMMARY_OVERRIDES.update(%r)\n" % S)

    # 3) news.json 回填
    fixed = 0
    for it in data["items"]:
        if it.get("title") in FIX:
            it["title_zh"], it["summary_zh"] = FIX[it["title"]]
            it["translated"] = True
            it["method"] = "manual_patrol_0700_1209"
            fixed += 1
    dump(nj, data)
    print("[fix0700] 定稿 %d 条；覆盖表 标题%d / 摘要%d" % (fixed, len(to), len(so)))
    for t in FIX:
        print("  -", t)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
