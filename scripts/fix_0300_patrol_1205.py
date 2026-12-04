# -*- coding: utf-8 -*-
"""03:00 巡检：定稿本轮 4 条 NLLB 机翻硬伤。

03:00 整点抓取新增 4 条，机翻存在明显硬伤：
- Jensen Huang 证词：「使得 Nvidia 的混乱变得更大」语义别扭；
- Trump 反复横跳：「进行翻击，还是他？」不可读；
- Simon Willison 通讯：栏目名连成一团、「里曼假设」应为「黎曼猜想」；
- IBM CoFrNets：「持续分数」应为「连分数」、「输送或关注层」应为「前馈层或注意力层」。

沿用定点定稿（全量重译会覆盖历史人工定稿），写入 news.json +
两覆盖表 + 报告，随后用 regen_overrides.py 同步代码层覆盖表。
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "news.json")
T_OVR = os.path.join(BASE, "data", "titles_override.json")
S_OVR = os.path.join(BASE, "data", "summaries_override.json")
STAMP = "0300patrol1205"

# (英文标题片段, 定稿中文标题, 定稿中文摘要)
FIX = [
    (
        "Jensen Huang’s testimony has made Nvidia’s mess a lot bigger",
        "黄仁勋的证词让英伟达的麻烦越闹越大",
        "黄仁勋前往国会山，本想平息一桩芯片走私传闻，结果却适得其反。",
    ),
    (
        "Trump is flip-flopping on Jensen Huang — or is he?",
        "特朗普在黄仁勋问题上反复横跳——还是说并非如此？",
        "9 月，特朗普总统在白宫外的一场 AI 简报会上与英伟达 CEO 黄仁勋同框（图：Getty Images）。"
        "目前特朗普仍在力挺陷入风波的英伟达 CEO 黄仁勋——至少暂时如此。"
        "周五上午，在黄仁勋接受参议院银行委员会为期两天的质询后，特朗普对记者表示，"
        "他认为听证会「没有任何犯罪行为，当然没有」。而就在前一天，特朗普还告诉《纽约时报》"
        "「共和党人想怎么做、怎么舒服就怎么做」，并质疑黄仁勋，引发外界猜测他正与黄仁勋划清界限。"
        "特朗普说：「我希望全部真相浮出水面，无论真相是什么，我都希望它被公开。」"
        "不过特朗普目前还没有放弃黄仁勋。",
    ),
    (
        "November sponsors-only newsletter",
        "11 月赞助人专属通讯",
        "我刚刚发出了 11 月版的赞助人专属月度通讯。如果你是赞助人（或现在开始赞助），可以在这里阅读。"
        "本期内容包括：AIE 代码峰会上的 LLM 拐点、Lenny's Podcast 上关于 LLM 工程影响的讨论、"
        "我的 Claude 使用月、Fable 5.2、面向编码智能体的外部沙箱、Claude 帮助解决黎曼猜想、11 月的模型发布。"
        "我的 10 月通讯现在也可在这里查看，让你先睹为快。每月 10 美元，即可比免费版提前一个月阅读！",
    ),
    (
        "IBM Open-Sources CoFrNets for Parameter-Efficient AI Models",
        "IBM 开源 CoFrNets，助力参数高效的 AI 模型",
        "IBM Research 于 2026 年 12 月 4 日宣布开源 CoFrNets——一种受连分数启发的神经网络层的 PyTorch 实现。"
        "在近期的语言模型实验中，该方案以少 30% 至 50% 的参数量取得了有竞争力甚至更优的性能。"
        "该代码可替换语言模型中的前馈层或注意力层。",
    ),
]


def backup(path):
    if os.path.exists(path):
        shutil.copy2(path, path + ".bak." + STAMP)


def main():
    for p in (DATA, T_OVR, S_OVR):
        backup(p)

    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    with open(T_OVR, "r", encoding="utf-8") as f:
        titles = json.load(f)
    with open(S_OVR, "r", encoding="utf-8") as f:
        summaries = json.load(f)

    fixed = 0
    for frag, title_zh, summary_zh in FIX:
        hit = None
        for it in data.get("items", []):
            if frag in it.get("title", ""):
                hit = it
                break
        if not hit:
            print("[fix] 警告：未命中条目 %r" % frag, flush=True)
            continue
        en = hit["title"]
        hit["title_zh"] = title_zh
        hit["summary_zh"] = summary_zh
        hit["method"] = "manual"
        hit["translated"] = True
        hit.pop("needs_retranslate", None)
        hit.pop("retranslate_attempts", None)
        titles[en] = title_zh
        summaries[en] = summary_zh
        fixed += 1
        print("[fix] 定稿：%s" % title_zh, flush=True)

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(T_OVR, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=2)
    with open(S_OVR, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=2)

    print("[fix] 回填 %d 条人工定稿；两覆盖表已更新" % fixed, flush=True)
    assert fixed == len(FIX), "定稿条数不符"

    sys.path.insert(0, BASE)
    import report
    report.main()
    print("[fix] 摘要报告已重建", flush=True)


if __name__ == "__main__":
    main()
