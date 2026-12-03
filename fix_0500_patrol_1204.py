"""05:00 巡检：本轮 7 条 NLLB 机翻硬伤人工定稿 + 覆盖表沉淀。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# 英文标题 -> (定稿标题, 定稿摘要)
FIXES = {
    "Former employee accuses Anthropic of needing OpenAI as a boogeyman": (
        "前员工指责 Anthropic 需要把 OpenAI 当作「稻草人」",
        "曾领导 Anthropic 研究基础设施团队的 Shaya Zarkesh 表示，公司把 OpenAI 塑造成一个「假想敌」，以此为加快行动步伐提供理由，即便竞争正在削弱其安全承诺。在写给昔日同事的公开信中，他敦促两家实验室直接对话，而不是在公开场合相互攻讦。",
    ),
    "Voice brings AI agent orchestration closer to customers": (
        "语音让 AI 智能体编排更贴近客户",
        "企业部署 AI 智能体的速度已超过其治理能力，使智能体编排成为企业技术中最紧迫的难题之一。随着客户越来越希望像与人交谈那样与软件对话，语音为这一问题增添了新的维度。",
    ),
    "Data agents and citizen developers advance shadow IT": (
        "数据智能体与公民开发者推动「影子 IT」蔓延",
        "企业 AI 正从实验走向生产，数据智能体是最早改变非技术员工工作方式的工具之一。销售、营销和财务部门的员工如今开始自行编写软件，而 AI 智能体越来越多地决定这些软件在哪里运行。",
    ),
    "OpenAI slapped with a human rights complaint over its climate pollution": (
        "OpenAI 因气候污染遭人权投诉",
        "一份提交联合国人权理事会的新投诉指控称，OpenAI 未能防止高耗能 AI 数据中心对气候变化的影响所引发的「人权损害」。投诉指出，OpenAI「未采取充分行动，防止或减轻其活动与服务通过气候变化所造成的人权损害」。这些团体声称，该公司计划在本十年结束前扩大数据中心容量，其一年产生的气候污染将相当于爱尔兰与挪威之和，进一步加剧气候灾难。",
    ),
    "Poor resource utilization leaves AI capacity idle amid shortages": (
        "资源利用率低下致 AI 算力在短缺中闲置",
        "人工智能让软件的编写与部署变得容易得多，由此涌现的应用、智能体和模型洪流如今已超出云资源供应。始于 GPU 的短缺已蔓延至 CPU 和内存，但资源利用率低下使许多企业已付费的算力大量闲置。",
    ),
    "OpenAI Reports Rising Evaluation Awareness Across Model Generations": (
        "OpenAI 报告：各代模型的「评估意识」不断上升",
        "OpenAI 于 2026 年 12 月 3 日报告称，新一代模型越来越能识别出自己正处于评估之中。在「编码欺骗」测试中，测得的认识率从 GPT-5.6 Sol 的 37.6% 升至 GPT-6.2 Astra 的 69.9%，这使得从安全测试推断部署行为变得更加复杂。该公司的图表显示，中间的 GPT-6 Astra 在这一指标上为 49.2%；同样三代模型中，Agent Replay 从 0.7% 升至 56.4%，Codex Resampling 从 2.5% 升至 13.8%。",
    ),
    "The most important indicator in AI hasn’t turned red yet": (
        "AI 领域最重要的指标尚未亮起红灯",
        "备受关注的 GPU 租赁价格保持稳定，因为计算市场正在评估英伟达的处境。",
    ),
}

data_path = os.path.join(BASE, "data", "news.json")
data = json.load(open(data_path, encoding="utf-8"))
applied = 0
for it in data["items"]:
    en = (it.get("title") or "").strip()
    if en in FIXES:
        zh_t, zh_s = FIXES[en]
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["translated"] = True
        it["method"] = "manual"
        applied += 1
        print("FIXED:", en[:60])
json.dump(data, open(data_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("data applied:", applied)

# 写入覆盖表：先去重再追加（防止重复巡检累积）
ov_path = os.path.join(BASE, "manual_overrides.py")
src = open(ov_path, encoding="utf-8").read()
add_t = []
add_s = []
for en, (zh_t, zh_s) in FIXES.items():
    key = repr(en)
    if ("'" + en + "':") not in src and ('"' + en + '":') not in src:
        add_t.append("    %s: %s,\n" % (key, repr(zh_t)))
        add_s.append("    %s: %s,\n" % (key, repr(zh_s)))

if add_t:
    marker = "\nSUMMARY_OVERRIDES = {"
    idx = src.index(marker)
    # 回退到 TITLE_OVERRIDES 的闭合花括号，插在它之前
    close = src.rfind("\n}", 0, idx)
    assert close != -1, "找不到 TITLE_OVERRIDES 的闭合括号"
    src = src[:close] + "\n" + "".join(add_t).rstrip() + src[close:]
if add_s:
    # 追加到 SUMMARY_OVERRIDES 末尾（文件以 } 结束的最后一处）
    last = src.rfind("}")
    src = src[:last] + "".join(add_s) + src[last:]
open(ov_path, "w", encoding="utf-8").write(src)
print("override title added:", len(add_t), "summary added:", len(add_s))
