# -*- coding: utf-8 -*-
"""03:00 例行巡检定点人工定稿：本轮新抓 15 条资讯的 NLLB 直译硬伤修复。

沙箱休眠跨过 01:00/02:00 整点调度；03:00 巡检随平台拉起触发首轮抓取，
补抓 15 条（01:54~02:52 时段）。引擎就绪后已用 NLLB 回填译文，但专名
误译与机翻腔严重（Apple→"果"、ByteDance→"拜特丹斯"、CoreWeave→
"核心 Web"、DeepSeek→"深度搜索"、nephrologist→"脏病学家"、
Eversheds Sutherland→"艾弗什德斯·萨瑟兰"、Leah→"利雅"、
Keyfactor→"关键因素"、Jimeng→"吉门"等），遂按英文原文人工定稿，
写入 news.json、两覆盖表与代码层 manual_overrides.py。

不运行全量 retranslate.py：那会用模型译文覆盖存量 4000+ 条人工定稿。
本轮条目均无涉政敏感表述，全部定稿。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(BASE, "data", "news.json")
TITLE_OV = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OV = os.path.join(BASE, "data", "summaries_override.json")

POLISH = {
    "Keyfactor Adds Post-Quantum Readiness Dashboard to AgileSec": {
        "title_zh": "Keyfactor 为 AgileSec 新增后量子就绪仪表板",
        "summary_zh": "Keyfactor 为 AgileSec 增加了后量子密码学（PQC）就绪仪表板，并支持导入加密物料清单（CBOM），让安全团队可用一份清单评估量子暴露与迁移进度。2026 年 12 月 14 日的更新还引入 Rapid7 与 SentinelOne 集成，可借组织已在使用的安全工具扩展发现能力。仪表板覆盖 AgileSec 所分析的加密内容。",
    },
    "DeepSeek's V4.1-Flash-1214 update speeds up agents with parallel tool calls and expanded computer control": {
        "title_zh": "DeepSeek V4.1-Flash-1214 更新通过并行工具调用与更强的计算机控制能力提升智能体速度",
        "summary_zh": "DeepSeek 正在为 V4.1-Flash 增加并行工具调用，称其可帮助智能体大幅更快地完成任务。尽管基准分数大幅跃升，该模型仍明显落后于领先的闭源模型，且差距甚至可能略有扩大。但在某些情况下，DeepSeek 的价格仍远低于西方竞争对手。",
    },
    "CoreWeave Closes $4.3B Delayed-Draw Term Loan to Expand AI Infrastructure": {
        "title_zh": "CoreWeave 完成 43 亿美元延迟提取定期贷款，用于扩建 AI 基础设施",
        "summary_zh": "CoreWeave 已完成一笔由投资级客户长期合同支持的 43 亿美元投资级延迟提取定期贷款。该公司 2026 年 12 月 14 日的公告称，这笔融资将支持其持续大规模扩建 AI 基础设施，同时进一步降低加权平均债务成本。该 DDTL 4.5 额度定价为 SOFR 加 300 个基点，按当前一个月期 SOFR 并计入原始发行折扣影响，隐含收益率为 7.4%。贷款于 2032 年 12 月到期。",
    },
    "Kara Raises $8.2M Seed Round to Make Diamond Heat Spreaders In-House": {
        "title_zh": "Kara 融资 820 万美元种子轮，自建钻石热扩散器产线",
        "summary_zh": "据 TechCrunch 2026 年 12 月 14 日报道，Kara 完成由 Initialized Capital 领投的 820 万美元种子轮融资，天使投资者 Paul Graham、Matt Bellamy 与 Jason Miller 参与。这家旧金山初创公司计划扩充团队，并在美国建立工厂，自行培育钻石并将其键合到芯片上。Kara 初期瞄准 AI 数据中心，提供超薄钻石热扩散器——这类组件可将热量从集中热点导出。",
    },
    "The AI clone economy": {
        "title_zh": "AI 克隆经济",
        "summary_zh": "10 月，我与 Brian Michel 通了一次愉快却令人不安的电话。他是一位半退休的肾脏病学家（即治疗肾脏疾病的医生），当时人在新泽西州家中。我向他了解自己被付费训练成 AI 克隆体的经历。付钱给 Michel 的是一家名为 Brox 的初创公司，已招募一千多名像他这样的医生。模式很简单：Brox 采访医生，了解他们如何思考与开处方（报酬高达 3000 美元），再用他们的回答为每位医生成一个 AI「克隆」。随后该公司向制药公司收费，让他采访这些克隆做市场调研——它们比医生本人更便宜、更容易约访。在我今天发表的文章中写道，这远不只是医生的副业。",
    },
    "ByteDance's Seed3D 3.0 generates 3D objects with 4K geometry and 8K textures": {
        "title_zh": "字节跳动 Seed3D 3.0 生成具备 4K 几何与 8K 纹理的 3D 物体",
        "summary_zh": "字节跳动的 Seed3D 3.0 可生成具备 4K 几何与 8K 纹理的 3D 物体。用户可从五个精度级别中选择，适用于从设计草图到 3D 打印等各类任务。该系统还能把复杂物体拆解为可单独编辑的部件，并生成用于机器人测试的仿真模型。",
    },
    "Apple is delaying Siri Recap and Live Rewind": {
        "title_zh": "Apple 推迟推出 Siri Recap 与 Live Rewind",
        "summary_zh": "Siri Recap 与 Live Rewind 将继续停留在开发者与公开测试版。图片：Amelia Holowaty Krales / The Verge。Apple 正在推迟 Siri Recap 与 Live Rewind 这两项功能——它们本可让用户把 Apple Watch Series 12 与 Ultra 4 变成始终倾听的设备。Apple 发言人 Nikki Rothberg 在发给 The Verge 的官方声明中表示：「我们正在推迟 Siri Recap 与 Live Rewind 的公开发布，同时继续完善它们，并处理来自客户与更广泛社区的反馈。」Apple 的一篇新闻稿也确认，这些功能仍将在开发者与公开测试版中提供。",
    },
    "DeepSeek-V4.1-Flash-1214 Adds Computer Use and Parallel Tool Calls": {
        "title_zh": "DeepSeek-V4.1-Flash-1214 新增计算机操作与并行工具调用",
        "summary_zh": "DeepSeek 发布了 DeepSeek-V4.1-Flash-1214，这是其 V4.1-Flash 模型的开放权重更新，现已在网页、应用与 API 上线。该版本面向智能体开发者，新增桌面计算机操作与并行工具调用能力。权重以 MIT 许可证在 Hugging Face 与 ModelScope 发布。速览：规模为 552B MoE 主干加 196B Engram 记忆；预填充阶段激活 8B、解码阶段激活 16B；支持 100 万 token 上下文。运行于多 GPU 服务器，检查点约 511 GB，vLLM 列出最低 614 GB 显存（例如一台 8×H200 节点）。专家采用 MXFP4，其余为 MXFP8。性能方面：在智能体基准上较 1017 提升显著，但多数项目仍落后于顶级闭源模型。最佳成绩为 SWE-sweep 13.1，是 DeepSeek 六模型表格中的最高分（Claude Opus 5.5 为 10.1）；最差为 THU-ResearchMath 65.7，而 GPT 6.2 Sol 为 86.2。",
    },
    "Apple’s iOS 27.3 update expands Siri AI": {
        "title_zh": "Apple 的 iOS 27.3 更新扩展 Siri AI 功能",
        "summary_zh": "Apple 刚刚发布 iOS 27.3，为 Siri AI 带来扩展功能，并对 iPhone 上的 Safari、健康与 Apple TV 应用做了额外更新。这是自 Apple 于 9 月随 iOS 27 推出备受期待的 Siri AI 大改版以来的又一次重大软件更新；据彭博社报道，明年恰逢 iPhone 20 周年，iOS 28 预计将带来更侧重多任务处理的重大更新。借助 iOS 27.3，Siri AI 现可在 Apple 自家应用（如信息、邮件、音乐、照片与日历）中执行更多操作，而不只是回答问题或响应基础语音指令。",
    },
    "Apple Keeps Siri Recap and Live Rewind in Beta as 27.3 Updates Ship": {
        "title_zh": "随着 27.3 更新发布，Apple 将 Siri Recap 与 Live Rewind 继续留在测试版",
        "summary_zh": "Apple 于 2026 年 12 月 14 日发布的 27.3 软件，将 Siri Recap 与 Live Rewind 继续留在开发者与公开测试版，使这两项对话功能暂不对兼容 Apple Watch 机型的普通用户全面开放。此次免费更新仍扩展了 Siri AI 的跨应用能力与语言支持，而对话回顾与总结功能仍在单独的测试轨道上运行。",
    },
    "Eversheds Sutherland Plans to Deploy Leah AI in Its General Counsel’s Office": {
        "title_zh": "Eversheds Sutherland 计划在其总法律顾问办公室部署 Leah AI",
        "summary_zh": "供应商退回一份合同，其中含有公司很少接受的一项条款。必须有人发现这处改动、调出相应政策，并把文件交给能拍板的律师。这类工作往往横跨电子邮件、合同软件与审批队列。Eversheds Sutherland 的国际业务团队正计划通过在其集团总法律顾问办公室部署 Leah Maestro，来处理这类交接任务。",
    },
    "ByteDance Seed Releases Seed3D 3.0 With Component-Level Refinement": {
        "title_zh": "字节跳动 Seed 发布 Seed3D 3.0，支持组件级精细调整",
        "summary_zh": "即梦（Jimeng）网页用户现可使用字节跳动 Seed 的 Seed3D 3.0，将参考图像转化为精细的 3D 物体，并对选定组件进行精细调整，同时保留模型其余部分。该模型于 2026 年 12 月 14 日正式发布，新增可选几何精度、多视图参考与更高分辨率纹理，让创作者能更好地控制结构与表面——这些是单张图像无法确定的部分。",
    },
    "Google's new Gemini agent and Gemini 4 Live turn AI into an autonomous assistant": {
        "title_zh": "Google 新推出的 Gemini 智能体与 Gemini 4 Live 让 AI 成为自主助理",
        "summary_zh": "Google 正把 Gemini 打造成一个可自主行动的日常助理。新的 Gemini 智能体把问题、计划与后台任务整合进一段持续的对话，连接到 Google 应用，并会在每天早晨无需提示的情况下主动汇报。该智能体将率先在四个国家推出，而 Gemini 4 Live 正以 70 多种语言在全球上线。",
    },
    "AI Feature Films Test the Limits of Model Consistency": {
        "title_zh": "AI 长片测试模型一致性的极限",
        "summary_zh": "字节跳动的视频 AI 模型能生成 1960 年代的利物浦街道，却做不出利物浦口音。于是 Jenny Krakovsky 亲自出演了自己那部 AI 生成的利物浦犯罪长片中的每一个角色。她并非利物浦人，但从小在利物浦口音者身边长大，自称口音已相当地道，连真正的利物浦人都说她学得很像。她录下每句台词，再用 ElevenLabs 把自己的表演转成每个角色各自的声音，逐场景把对白拼接起来。音频驱动了其余一切：她把它以 15 秒一段（模型能处理的上限）连同每个场景的开场图像，送入字节跳动的 Seedance 2.0 视频模型。模型返回的视频片段里，屏幕上的角色说着她的台词——但每次只有 15 秒实在太慢了。",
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
