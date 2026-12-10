# -*- coding: utf-8 -*-
"""2026-12-10 08:00 巡检：整点抓取新入库 6 条机翻硬伤定稿。

硬伤类型：
1) 专名误译：Anthropic->人类、Cohere->协同/科赫、Amca->阿姆卡土地、
   Andreessen Horowitz->安德烈森·霍罗维茨、J.P. Morgan->J.P。摩根。
2) 术语误译：Series C->C 系列（应为 C 轮）、word-level timestamps->字面级时刻标签、
   dictation->检测、performance->绩效、source controls->源头控制器、
   misalignment->误配/错误排列。
3) 病句：Dots->点智能体、43%少的信息、漏译第二句等。

三层覆盖：news.json 回填 + JSON 覆盖表 + 代码层覆盖表（regen_overrides 再生）。
"""
import json
import os
import report

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
N_JSON = os.path.join(BASE, "data", "news.json")

FIXES = [
    ("b53d857459a26b76a2c158b9f561de17",
     "OpenAI 在小规模测试中试行 Dots 智能体主动拨打电话",
     "OpenAI 开始进行小规模测试，允许 Dots 智能体主动拨打电话：用户的 dot 可代表用户发起通话，将该产品从用户通过 ChatGPT 中的 dot 主动发起的语音对话进一步延伸。在 OpenAI 从事 Dots 与 ChatGPT 工作的 Samir 于 2026 年 12 月 9 日表示，该智能体始终会表明自己是 AI 助手。"),
    ("c8057b9601c36d63dfa6aecb03b3f6e2",
     "Cohere 发布 Transcribe 2.0 与 4.5 亿参数 Nano 语音识别模型",
     "Cohere 发布了拥有 20 亿参数的开放权重语音识别模型 Cohere Transcribe 2.0，同时推出参数量更小的 Transcribe 2.0 Nano（4.5 亿参数）。两者均采用 Apache 2.0 许可证，支持 14 种语言。相比 2026 年 3 月的版本，Transcribe 2.0 新增词级时间戳与自动语言检测功能。对开发者而言，这是适用于批量转写、听写与会议流程的宽松许可选择。要点速览——规模：20 亿参数（Nano：4.5 亿）；编码器—解码器架构，超过 35 秒的音频会在静音处自动切分；运行：已在单张 H100、H200 与 B200 GPU 上完成基准测试，Model Vault 每个副本使用 1 张 H100 80GB，Nano 面向消费级设备；性能：发布时在 Open ASR 排行榜上位列开放模型第一、总榜第三（Cohere 自报）。最佳成绩为 FLEURS 14 种语言平均词错误率（WER）2.99%；最差为 CS-FLEURS 语码转换场景 WER 21.16%。"),
    ("0f99115488d4b6bbca74ff232332c93a",
     "OpenAI 称 ChatGPT 针对涉及「伤害他人风险」的对话推出新干预措施",
     "OpenAI 详细介绍了 ChatGPT 中的新保障措施，用于干预「表现出持续且令人担忧的暴力倾向」的对话，包括对话内自动警告、结束对话以及暂停用户账号访问权限。该公司称，在测试中，开启这些保护的账号发送被判定为「显示可能对他人造成伤害风险」的消息数量减少了 43%。此举距加拿大 Tumbler Ridge 大规模枪击案（造成 8 人死亡、至少 25 人受伤）相关诉讼文件更新的报道仅一天。"),
    ("07045c9a16b9d8152d8447bc56344d78",
     "Anthropic 发现数据过滤可减少模型罕见的失准行为",
     "从预训练数据中过滤少量高风险材料，减少了 Anthropic 研究模型中一种罕见的失准行为，但并未彻底消除，也未能在更广泛的对齐评测中持续带来改善。在 2026 年 12 月 9 日公布的实验、基础模型评测与文本重叠分析中，Anthropic 指出，用于构建 Claude 模型的数据可能埋下有害模式，而后续的安全训练并不能可靠地将其抹除。"),
    ("605416820ea257ec626fe596aaaec1ae",
     "Google 为 Gemini Notebook 加入 Gemini 4 与来源控制功能",
     "据 Google 2026 年 12 月 9 日的公告，Google AI 订阅用户现可在 Gemini Notebook 中使用 Gemini 4 推理模型，汇总大型研究资料库、计算电子表格结果并获得更快的响应。面向所有用户开放的新网页搜索控制功能，还允许把对话限定在已上传的来源范围内。"),
    ("7456a4453fdb9ca811f911ca9f8fac50",
     "Amca 完成 9.6 亿美元 C 轮融资，将 AI 设计与物理测试结合",
     "Amca 已完成 9.6 亿美元 C 轮融资，用于打造一套结合 AI 与物理测试的工程系统，以重新设计那些难以采购的零部件。其在 2026 年 12 月 9 日发布的公告还披露了与 Tobyhanna 陆军仓库的合作协议，双方将在该仓库重新设计并联合生产关键部件。本轮融资包括由 Andreessen Horowitz 领投的 6.6 亿美元股权融资，以及由摩根大通（J.P. Morgan）与 Erebor Bank 联合安排的 3 亿美元债务融资。"),
]


def main():
    titles = json.load(open(T_JSON, encoding="utf-8"))
    summaries = json.load(open(S_JSON, encoding="utf-8"))
    news = json.load(open(N_JSON, encoding="utf-8"))
    by_id = {it["id"]: it for it in news["items"]}

    ok = 0
    for iid, zh_t, zh_s in FIXES:
        it = by_id.get(iid)
        if not it:
            print("[WARN] id 未找到:", iid)
            continue
        en = (it.get("title") or "").strip()
        titles[en] = zh_t
        summaries[en] = zh_s
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["method"] = "manual"
        it["translated"] = True
        ok += 1
        print("[FIX]", iid[:8], "->", zh_t)

    json.dump(titles, open(T_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(summaries, open(S_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(news, open(N_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("[OK] 08:00 定稿 %d 条；覆盖表 标题=%d 摘要=%d；news.json=%d 条"
          % (ok, len(titles), len(summaries), len(news["items"])))

    report.main()
    print("[OK] 报告已重生成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
