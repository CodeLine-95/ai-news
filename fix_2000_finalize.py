# -*- coding: utf-8 -*-
"""20:00 巡检：对 20 点调度新增 9 条的 NLLB 硬伤做人工定稿。

把定稿合并进 data/titles_override.json 与 data/summaries_override.json，
随后由 scripts/regen_overrides.py 同步到代码层，并回填本轮 data/news.json。
键为英文原标题 / 原摘要，值定稿只针对本轮 9 条，避免影响存量条目。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")
NEWS = os.path.join(BASE, "data", "news.json")

TITLE_FIX = {
    "Thick factory manuals were always out of date, so now AI just watches workers through head-mounted cameras":
        "厚重的工厂手册总是过时，如今 AI 只需通过头戴摄像头观察工人",
    "Perplexity says pairing a strong AI with a cheap one beats automatic model routers on agent tasks":
        "Perplexity 称，强弱模型搭配在智能体任务上胜过自动模型路由器",
    "SLF Adopts Harvey Legal AI Across Its Entire Professional Network":
        "SLF 在整个专业网络全面采用 Harvey 法律 AI",
    "Shuwei Shao Resigns as Lettall Chairman After Nvidia Chip Indictment":
        "邵舒伟在英伟达芯片指控后辞任 Lettall 董事长",
    "This developer got a real college diploma while an AI agent handled his coursework and exams":
        "一名开发者拿下真实大学文凭，课程与考试全由 AI 智能体代劳",
    "Cognizant Buys Ohpen to Launch AI Mortgage Utility in Europe":
        "Cognizant 收购 Ohpen，在欧洲推出 AI 抵押贷款服务平台",
    "Fujifilm issues warning as vibe-coded firmware goes viral":
        "AI 氛围编程固件走红，富士胶片发出警告",
    "Oracle Completes Gigawatt-Scale Abilene AI Campus Ahead of Schedule":
        "Oracle 提前完成吉瓦级 Abilene AI 园区",
    "OpenAI Skydive Brings Real-Time Voice Computer Use to ChatGPT on Mac":
        "OpenAI 发布 Skydive，为 Mac 版 ChatGPT 带来实时语音操控电脑能力",
}

SUMMARY_FIX = {
    "AI startups like Squint can turn footage of experienced factory workers into interactive training guides in minutes, solving a problem manufacturers struggled with for years. At ventilation equipment maker Nailor Industries, AI-guided changes to the production process alone raised daily output from 35 to 60 units. Meanwhile, Tesla and Figure are already collecting this kind of data specifically to train humanoid robots.":
        "Squint 等 AI 初创公司能在几分钟内把资深工厂工人的操作录像转化为交互式培训指南，解决制造商多年难题。在通风设备制造商 Nailor Industries，仅靠 AI 指导的生产流程调整就把日产量从 35 台提升到 60 台。与此同时，特斯拉与 Figure 已在专门收集此类数据用于训练人形机器人。",
    "A strong AI model that delegates subtasks to a cheaper one beats two automatic model routers on agent tasks, according to Perplexity.":
        "Perplexity 表示，在智能体任务中，让强大模型把子任务分派给更廉价模型的组合，表现优于两种自动模型路由器。",
    "Italian tax law firm SLF – Studio Legale e Fiscale and SLF Advisory, a company within the same network, are deploying Harvey’s legal AI platform throughout the SLF network, bringing tax consulting, tax litigation, Tax Control Framework and advisory work into one environment. Harvey’s December 15, 2026 announcement says the adoption follows a joint pilot and is intended to redesign processes and organizational structures, not simply add another application.":
        "意大利税务律所 SLF – Studio Legale e Fiscale 与同一网络内的 SLF Advisory，正在整个 SLF 网络部署 Harvey 法律 AI 平台，把税务咨询、税务诉讼、税务控制框架与顾问工作整合到同一环境。Harvey 于 2026 年 12 月 15 日宣布，此次采用源于一次联合试点，意在重构流程与组织结构，而非简单增加一款应用。",
    "Shuwei “Sam” Shao has resigned as chairman and director of Jiangsu Lettall Electronic, giving up every position at the company and its subsidiaries while remaining one of its actual controllers, according to a company filing disclosed on December 15, 2026. The departure took effect December 14, days after U.S. prosecutors unsealed a superseding indictment accusing him of helping divert servers containing Nvidia graphics processing units (GPUs) to China.":
        "根据 2026 年 12 月 15 日披露的公司文件，邵舒伟（Sam Shao）已辞去江苏莱特阿尔电子（Jiangsu Lettall Electronic）董事长及董事职务，放弃在该公司及其子公司的全部职位，但仍是其实际控制人之一。辞任于 12 月 14 日生效，此前数日美国检察官解封一份替代起诉书，指控他协助将装有英伟达图形处理器（GPU）的服务器转运至中国。",
    "Riley Walz enrolled an AI agent at Newlane University, an accredited school, and got a diploma after 22 courses and video exams without doing any studying himself. The agent turned in deliberately mediocre writing and fed him answers in real time during oral exams. Off-the-shelf cheating tools and agents like Muse now make it far easier for others to do the same.":
        "莱利·沃尔茨（Riley Walz）把一名 AI 智能体注册进获认证的 Newlane 大学，在修完 22 门课程和视频考试后拿到毕业文凭，自己却从未学习。该智能体刻意提交平平的作业，并在口头考试中实时给他递答案。现成的作弊工具和 Muse 之类的智能体让其他人更容易照搬。",
    "Cognizant has launched a shared mortgage service for European financial institutions, combining AI, operational delivery and automation with Ohpen’s cloud-native software for processing new loans and administering existing ones. The December 15, 2026 announcement also confirmed that Cognizant had completed its acquisition of Netherlands-headquartered Ohpen, whose lending platform forms the foundation of the new Mortgage Utility.":
        "Cognizant 面向欧洲金融机构推出共享抵押贷款服务，把 AI、运营交付与自动化同 Ohpen 的云原生软件结合，用于处理新贷款和管理存量贷款。2026 年 12 月 15 日的公告同时确认，Cognizant 已完成对总部位于荷兰的 Ohpen 的收购，后者的贷款平台构成这一新抵押贷款服务的基础。",
    "Custom camera firmware has exploded in popularity with the advent of accessible AI coding tools, but Fujifilm is dissuading photographers from jumping on the trend. In a statement released on Monday, Fujifilm warns that users who modify specifications or install anything other than \"Genuine Software\" on its digital cameras may \"cause damage\" to the device or void its warranty.":
        "随着易用的 AI 编程工具出现，定制相机固件大受欢迎，但富士胶片正劝阻摄影师别跟风。在周一发布的声明中，富士警告称，用户若修改规格，或在其数码相机上安装「正品软件」以外的任何东西，可能「损坏」设备或使保修失效。",
    "Oracle says it has completed its AI data-center campus in Abilene, Texas, ahead of schedule, marking full delivery of its first gigawatt campus. In its December 14, 2026 results announcement, Oracle said early delivery of cloud capacity, including Abilene, contributed to rapid cloud revenue growth, while accelerated capital spending left quarterly free cash flow negative.":
        "Oracle 称其位于得州 Abilene 的 AI 数据中心园区已提前完工，标志其首个吉瓦级园区全面交付。在 2026 年 12 月 14 日的业绩公告中，Oracle 表示包括 Abilene 在内的云容量提前交付推动了云收入快速增长，而加速的资本支出使季度自由现金流为负。",
    "OpenAI has released Skydive , a new interface in the ChatGPT desktop app for macOS. OpenAI Skydive lets ChatGPT watch your screen and operate your Mac while you speak or type. It replaces screenshot loops with a live video feed of the desktop. For developers, it is a bet that latency, not accuracy, is what holds computer-use agents back. TL;DR Size: Skydive is a product interface. It runs on the GPT-6 family, with computer use credited to GPT-6.1 Terra . Runs on: Any Mac with the latest ChatGPT desktop app. Inference runs in OpenAI’s cloud. Needs screen, mouse, keyboard and (for voice) microphone access. Windows is “soon”. Performance: “Similar” OSWorld 2.1 accuracy to existing computer use, at about 2 minutes per task, not 11. Best: 26x faster action speed (Fastest tier) versus existing computer use on GPT-6.1 Terra. Worst: No exact accuracy score.":
        "OpenAI 发布 Skydive，这是 macOS 版 ChatGPT 桌面应用中的新界面。Skydive 让用户说话或打字时，ChatGPT 能观看屏幕并操控 Mac，用桌面实时视频流取代截图循环。对开发者而言，这押注的是延迟而非准确率才是制约电脑操作智能体的瓶颈。要点：Skydive 是一个产品界面，基于 GPT-6 系列，电脑操作能力归功于 GPT-6.1 Terra；可在装有最新版 ChatGPT 桌面应用的任意 Mac 上运行，推理在 OpenAI 云端进行，需授权屏幕、鼠标、键盘及（语音所需）麦克风访问，Windows 版「即将推出」。性能方面：OSWorld 2.1 准确率与现有电脑操作「相当」，每任务约 2 分钟而非 11 分钟；最佳情况下操作速度比 GPT-6.1 Terra 上的现有方案快 26 倍（最快档）；不足是未给出确切准确率分数。",
}


def main():
    with open(T_JSON, encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_JSON, encoding="utf-8") as f:
        summaries = json.load(f)

    added_t = 0
    added_s = 0
    for k, v in TITLE_FIX.items():
        if titles.get(k) != v:
            added_t += 1
        titles[k] = v
    for k, v in SUMMARY_FIX.items():
        if summaries.get(k) != v:
            added_s += 1
        summaries[k] = v

    with open(T_JSON, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_JSON, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    # 回填本轮 data/news.json
    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    items = data if isinstance(data, list) else data.get("news", data.get("items", []))
    filled = 0
    for it in items:
        t = it.get("title")
        s = it.get("summary")
        if t in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[t]
            it["summary_zh"] = SUMMARY_FIX.get(s, it.get("summary_zh"))
            it["translated"] = True
            it["method"] = "manual"
            filled += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("[finalize] 标题定稿 %d 条 / 摘要定稿 %d 条 / 回填条目 %d 条" %
          (added_t, added_s, filled))


if __name__ == "__main__":
    main()
