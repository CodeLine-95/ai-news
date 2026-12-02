# -*- coding: utf-8 -*-
"""22:00 例行巡检：人工定稿本轮新增 5 条机翻硬伤并写入覆盖表。

NLLB 对专有名词存在硬伤（Motional→动作、Novee→创新、Anthropic→人类、
Sequoia back→回顾、Serve Robotics→机器人服务），人工定稿后同步写入
data/news.json 与两份 JSON 覆盖表，再由 scripts/regen_overrides.py
固化为代码层 manual_overrides.py，随发布生效。
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVERRIDE = os.path.join(BASE, "data", "titles_override.json")
S_OVERRIDE = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "2200patrol1202r2"

FIX = {
    "Serve Robotics Unveils Foundation Model for Shared-Space Navigation": (
        "Serve Robotics 发布面向共享空间导航的基础模型",
        "Serve Robotics 于 2026 年 12 月 2 日推出其「共享空间基础模型」（Shared-Space Foundation Model），称早期部署使人工监督员干预次数减少约三分之一，并在拥挤、复杂的环境中将机器人速度提升逾 50%。该端到端 AI 模型为一套新的自主系统提供动力，计划部署于 Serve 的整个机器人车队。模型结合激光雷达（LiDAR）与摄像头，通过解读社交线索推断附近行人的意图，并随场景变化调整机器人行进路线。",
    ),
    "Sequoia, Index, and Bessemer back Ora’s $75M bet to make the web ready for AI agents": (
        "红杉、Index 与 Bessemer 投资 Ora 7500 万美元，助其让网络为 AI 智能体做好准备",
        "成立仅六个月便估值达 4.35 亿美元的 Ora，正与 Google、Anthropic 和 OpenAI 合作开展 AI 智能体研究。",
    ),
    "Motional goes driverless in Las Vegas": (
        "Motional 在拉斯维加斯推出无人驾驶服务",
        "由现代汽车集团控股的自动驾驶公司 Motional，已通过 Uber 在拉斯维加斯推出全无人驾驶出租车（robotaxi）服务。",
    ),
    "Novee’s Infrastructure Pentesting takes offensive AI inside internal networks": (
        "Novee 的基础设施渗透测试将攻击性 AI 引入内部网络",
        "AI 渗透测试初创公司 Novee Cyber Security Ltd. 今日宣布推出「基础设施渗透测试」（Infrastructure Pentesting）新能力，将其自主攻击性 AI 延伸至内部网络，使安全团队能够观察攻击者如何向关键资产移动。",
    ),
    "Ambani’s Jio takes aim at the U.S. enterprise AI market in $480M venture with Accenture": (
        "安巴尼旗下 Jio 与埃森哲合资 4.8 亿美元，瞄准美国企业 AI 市场",
        "该合资企业将利用 Reliance 的业务资源开发和测试 AI 产品，并借助埃森哲（Accenture）的全球客户基础进行销售。",
    ),
    "Fish Audio Launches S3 Pro to Improve Voice Agent Pronunciation": (
        "Fish Audio 推出 S3 Pro，改善语音智能体的发音",
        "Fish Audio 于 2026 年 12 月 2 日发布 S3 Pro，将其旗舰文本转语音模型通过其网页版文本转语音工具、应用与 API 提供给实时语音智能体。生产环境 API 访问费用为每百万 UTF-8 字节文本 15 美元，与 S2.1 Pro 同价。该模型面向自动通话中难以预测的文本：订单号、地址、价格、药品名称和电子邮箱地址。Fish Audio 称，人工评审在 Artificial Analysis 的评测中判定 95.8% 的高难度文本片段发音正确（原文摘要在此处截断）。",
    ),
    "Meet IBM Granite Docling V2: A Family of Open 2B and 500M Models that Converts Pages to DocLang": (
        "IBM Granite Docling V2 登场：两款开源模型（2B 与 500M），将页面转换为 DocLang",
        "IBM 的 Docling 团队刚刚发布 Granite Docling V2。这是由 2B 和 500M 两款开源视觉语言模型组成的模型家族，均可通过单次处理将页面图像转换为完全结构化的文档。输出格式为 DocLang——一种开放标记语言，保留元素类型、页面位置与阅读顺序。对 RAG 与智能体开发者而言，这意味着用一个小模型取代原本拼接式的 OCR 与版面分析工具链。两款模型均以 Apache 2.0 许可发布。可通过 GPULeaderboard.com 的 Chrome 扩展查看部署选项与规格。要点速览：规模——2B 模型含输出头共 24.8 亿参数，500M 模型为 5.4 亿参数；vLLM 示例使用 32768 token 最大长度。运行环境：单块 H100 80GB（IBM 测试环境）、通过 MLX 在 Apple 芯片上运行（8 位约 4GB）、vLLM 与 Transformers。性能：2B 模型在 20502 页上取得 95.8 的内容准确率，领先 IBM 测试的所有模型。",
    ),
    "Community Health Centers Adopt Artera Voice AI for Patient Access": (
        "社区健康中心采用 Artera 语音 AI 改善患者就医接入",
        "Artera 于 2026 年 12 月 2 日宣布，Project Vida Health Center 与 San Joaquin Valley 联合健康中心已部署其语音 AI 智能体用于患者接入工作；据报告，Project Vida 在首月处理了超过 4000 通英语和西班牙语电话。两家机构均为联邦合格健康中心（FQHC）。这类机构常常服务于服务不足的多语种人群，而小型团队需要应对大量来电。",
    ),
    "Accenture and Jio Plan Enterprise AI Venture for US and Europe": (
        "埃森哲与 Jio 筹划企业 AI 合资公司，面向美国与欧洲市场",
        "埃森哲（Accenture）与 Jio Platforms 于 2026 年 12 月 2 日宣布达成协议，将成立一家为企业提供自主运营产品的公司，初期面向美国和欧洲市场。根据披露的出资计算，每方承诺投入 2.4 亿美元初始资本，合计 4.8 亿美元。双方将平等参与，预计业务于 2027 年中后期开始运营。",
    ),
    "Novo Nordisk Opens Autonomous AI Lab and Global Biotech Incubator": (
        "诺和诺德开设自主 AI 实验室与全球生物技术孵化器",
        "诺和诺德（Novo Nordisk）于 2026 年 12 月 2 日宣布，在马萨诸塞州沃尔瑟姆开设一座价值 2.5 亿美元的研发设施，其中设有融合 AI、机器学习、机器人与自动化的自主实验室。沃尔瑟姆同时被选为其全球生物技术孵化项目「Novo Horizon」的首个地点。",
    ),
    "Alibaba Qwen Releases Qwen-Audio-3.1-Live, a Full-Duplex Voice Model That Talks While Agents Work": (
        "阿里通义千问发布 Qwen-Audio-3.1-Live：全双工语音模型，可边工作边对话",
        "阿里通义千问团队发布 Qwen-Audio-3.1-Live，这是一款面向实时通话与任务处理的全双工语音模型。Qwen-Audio-3.1-Live 是一项托管语音服务，可同时倾听、说话并将任务交给后端模型。据 X 上的发布帖介绍，它支持自定义后端模型与现有商务智能体系统。可通过 GPULeaderboard.com 的 Chrome 扩展查看部署选项与规格。要点速览：规模——每次会话配置最大输入 64K。运行环境：仅限阿里云（新加坡与北京），不提供权重；用户侧需准备 WebSocket 客户端与 16 kHz PCM 音频。性能：官方自报的双工表现强劲，但未提供延迟数据，也无独立评测。最佳成绩：FDB-V3 上工具调用 F1 达 92.1（官方自报）；最差：FDB-V3 上 pass@1 为 58.0，即约四成任务首次尝试即失败。",
    ),
    "Cognex Closes RealSense Deal, Adding Depth Sensing for Robots": (
        "康耐视完成收购 RealSense，为机器人增添深度感知能力",
        "康耐视（Cognex）于 2026 年 12 月 2 日宣布已完成对 RealSense 的收购，为其工业机器视觉业务增添深度传感摄像头与机器人感知能力。监管文件显示，该交易于 2026 年 12 月 1 日以约 5 亿美元完成，仍需按惯例进行调整。康耐视以资产负债表现有现金和投资支付了此次收购。",
    ),
}


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def save(p, obj):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    # 备份三份数据文件
    for p in (DATA, T_OVERRIDE, S_OVERRIDE):
        shutil.copy2(p, p + ".bak." + STAMP)

    data = load(DATA)
    hits = 0
    for it in data.get("items", []):
        fix = FIX.get(it.get("title"))
        if fix:
            it["title_zh"], it["summary_zh"] = fix
            it["translated"] = True
            it["method"] = "manual"
            hits += 1
    save(DATA, data)

    t = load(T_OVERRIDE)
    s = load(S_OVERRIDE)
    for en, (zh_t, zh_s) in FIX.items():
        t[en] = zh_t
        s[en] = zh_s
    save(T_OVERRIDE, t)
    save(S_OVERRIDE, s)

    print("[fix] 命中并定稿 %d/%d 条" % (hits, len(FIX)))
    print("[fix] 标题覆盖表 %d 条 / 摘要覆盖表 %d 条" % (len(t), len(s)))
    return 0 if hits == len(FIX) else 1


if __name__ == "__main__":
    raise SystemExit(main())
