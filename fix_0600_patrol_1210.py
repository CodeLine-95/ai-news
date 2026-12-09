# -*- coding: utf-8 -*-
"""2026-12-10 06:00 每小时例行巡检：译文质量修复。

本轮质检发现 8 条 NLLB 机翻硬伤（7 条当日凌晨条目 + 1 条历史遗留），
主要集中在专名音译生硬与术语误译：
1) artifacts -> 「文物/人工物」（应为「工件/制品」，Claude/Cloudsmith 语境）。
2) top-secret -> 「密钥」（应为「最高机密」）。
3) Hyperhands -> 「超手」、Dexterous Hand -> 「精华手」、Pin-Free -> 「无皮」。
4) BoldTrail -> 「胆拖」、LlamaIndex Evaluate 标题结构错乱。
5) TaxGPT / CIA / Inside Real Estate 等语义病句修正。

三层覆盖：news.json 回填 + JSON 覆盖表（标题/摘要）+ 代码层覆盖表
（scripts/regen_overrides.py 再生 manual_overrides.py），随后 report.main() 重生报告。
"""
import json
import os
import report

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
N_JSON = os.path.join(BASE, "data", "news.json")

# (id, 定稿中文标题, 定稿中文摘要)
FIXES = [
    ("a24afdd12faa7a836519b6f24d6c0f5a",
     "Anthropic 推出 Claude Explore 测试版，支持复用共享「工件」",
     "2026 年 12 月 9 日，Anthropic 推出 Claude Explore 测试版，为符合条件的团队与企业组织提供网页和桌面入口，用于查找同事制作的「工件」——即通过向 Claude 描述而生成的工具和其他创作成果。员工可改造这些工件，而不必重复造轮子；另设独立公共画廊，任何人无需登录即可浏览精选作品；该公共页面在欧盟和英国不可用。"),
    ("aacc3a584bc7e809083d8dfab6e811f2",
     "据报道，美国中央情报局首次向美国私营 AI 公司共享最高机密情报",
     "据《华盛顿邮报》报道，美国中央情报局（CIA）正在向 OpenAI、Anthropic、Google 等美国领先企业共享有关中国 AI 研究的最高机密情报，并专门为此成立了一个新部门。此举打破了长期以来的规定，即不得与私营公司分享间谍活动成果。"),
    ("35781a800ab7903fde8487a9023dd935",
     "TaxGPT 调查：18% 受访者称 AI 改变了所在公司的服务、定价或人员配置",
     "TaxGPT 对 572 名已使用 AI 的税务专业人士开展的调查发现，很少有人表示 AI 改变了其公司的销售内容、收费方式或项目人员配置。"),
    ("caf17a41f2ba2d59fa17ac822ebe64ba",
     "Hyperhands 发布 F1 灵巧手，采用无销钉仿生关节",
     "Hyperhands 于 2026 年 12 月 9 日宣布，其 F1 肌腱驱动仿生灵巧手在迪拜 GITEX Global 2026 展会上完成海外首秀。该手拥有 37 个自由度（DOF），结合无销钉仿生关节与肌腱驱动传动，旨在让机器人在真实环境中执行复杂任务时具备更强的适应性、精度与类人操作能力。迪拜的展示不止于单一硬件组件。"),
    ("5a312fe975887b172cbde3a499c8a527",
     "BoldTrail 将 CRM 与后台办公工作流带入 ChatGPT",
     "Inside Real Estate 在一份公司新闻稿中宣布，房地产经纪人、团队负责人和经纪商现在可通过 BoldTrail 与 BoldTrail BackOffice 两个独立插件，在 ChatGPT 中处理客户关系管理（CRM）、交易和佣金事务。这些连接将销售与运营记录整合到同一个助理中，同时确保每位用户仍受其现有 BoldTrail 账户权限的约束。"),
    ("bfbcae96ae4c488bb27aad35b1cd588a",
     "Claude 新探索页面可查找同事创建的「工件」",
     "Anthropic 还将发布一个精选的公共「工件」页面。"),
    ("665df07bf0367097d1da12a5dfc09bc5",
     "LlamaIndex 推出 Evaluate，测试文档 AI 的质量与成本",
     "文档 AI 团队现在可使用 LlamaParse 中的 Evaluate，对自己的文档测试解析与提取效果，并同时查看质量分数与以积分计的处理成本。LlamaIndex 于 2026 年 12 月 9 日推出该工作流，提供一种可控方式，将不同层级和配置与经用户审核的基准真相进行比较。内置的免费样本集附带准备好的基准真相，让用户上传自己的文件前即可试用该流程。"),
    ("1305af2d585c4ea37adeca60943ca310",
     "Cloudsmith 将 AI 智能体技能纳入制品仓库管控",
     "2026 年 11 月 9 日，Cloudsmith 在 KubeCon 上宣布推出 AI 智能体技能注册表，将其制品管理平台扩展到 AI 编码智能体使用的指令文件与脚本。该版本在现有软件包基础上增加了技能来源、版本与访问控制。技能与 Claude 插件现存放于 Cloudsmith 的多格式仓库中，该公司称其支持超过 30 种制品格式。"),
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
    print("[OK] 定稿 %d 条；覆盖表 标题=%d 摘要=%d；news.json=%d 条"
          % (ok, len(titles), len(summaries), len(news["items"])))

    report.main()
    print("[OK] 报告已重生成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
