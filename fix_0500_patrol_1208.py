"""0500 巡检质量修复：为 05:00 新增条目写入人工定稿译文并固化覆盖表。

NLLB 对品牌名与专有名词存在稳定偏差（Color→颜色、Suno→苏诺、
paper→纸质），无法靠同一引擎重译解决；沿用项目既有的人工覆盖表机制。
"""
import json
import os

import report

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "news.json")
T_OVER = os.path.join(BASE, "data", "titles_override.json")
S_OVER = os.path.join(BASE, "data", "summaries_override.json")

FIXES = {
    "Suno wants to redefine what counts as AI-generated music with new label": (
        "Suno 推出新标签，重新界定「AI 生成音乐」的边界",
        "新标签并不表示创作过程中完全没有使用 AI 或仅少量使用。",
    ),
    "Alibaba’s HappyWan Arrives on Fal With 45-Second AI Video Generation": (
        "阿里 HappyWan 上线 Fal，单次可生成 45 秒 AI 视频",
        "fal 于 2026 年 12 月 7 日在其平台上线阿里的 HappyWan，单次生成即可产出最长 45 秒、包含对白、音乐与音效的视频。此次发布将更长的场景时长与参考控制能力及覆盖生成、编辑、扩展的五种工作流结合，为创作者提供的不再只是「文本提示转片段」工具。HappyWan 是阿里 Wan 系列第四代模型，接替 Wan 3。",
    ),
    "Claude Code Access Raised Project Starts Without Clear Paper Gains": (
        "开放 Claude Code 使用权限后研究项目增多，但论文产出未见明显提升",
        "Anthropic 研究人员于 2026 年 12 月 7 日报告：获得两个月免费 Claude Max 账号和 Claude Code 教程的定量社会科学研究者，在六个月内启动实证研究项目的比例比对照组高 14%。这项随机试验未发现已发布或已投稿论文数量、LLM 评分的论文质量以及 AI 出现前预估工作量有统计意义上的提升，说明项目启动增多，但已完成的研究并未随之增长。",
    ),
    "Color Raises $12.5M in Total Funding and Opens AI Assistant to All": (
        "Color 累计融资 1250 万美元，向所有用户开放 AI 助理",
        "Color 联合创始人 Kevin Jiang 于 2026 年 12 月 7 日宣布，这家初创公司已累计融资 1250 万美元用于打造主动式 AI 助理，并向所有人开放产品。该金额为迄今累计融资额，并非单独披露的新一轮融资规模；Jiang 称 NFX 领投，Speedrun、Parable VC 及其他未具名投资方参投。据 Color 产品网站，该助理可在 Mac 或 Windows 的浏览器中运行，无需安装。",
    ),
    "Sans AI font turns scraped web text into gibberish for AI bots": (
        "「Sans AI」字体让网页文字对 AI 爬虫变成乱码",
        "澳大利亚 RMIT 大学开发了「Sans AI」字体，使文字对 AI 机器人不可读，而人类仍能正常阅读。一款 Chrome 扩展会随机替换每个字母背后的编码，令抓取程序得到乱码。不过，该工具无法保护截图中的文字。",
    ),
    "Suno Plans Human-Authored Badges and Private Song Liner Notes": (
        "Suno 计划推出「人类创作」徽章与私密歌曲内页说明",
        "Suno 于 2026 年 12 月 7 日宣布，未来数周将推出「内页说明」（Liner Notes）和人类创作徽章，为创作者提供可选方式，记录并标示其借助 Suno 技术制作歌曲中的人工投入。只有人类创作贡献达到可验证最低标准的歌曲才有资格获得徽章；「内页说明」则为私密、仅供查看的链接，描述一首歌背后的创作巧思与付出。",
    ),
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dump_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    data = load_json(DATA)
    titles = load_json(T_OVER)
    summaries = load_json(S_OVER)
    patched = 0
    for it in data["items"]:
        en = (it.get("title") or "").strip()
        if en not in FIXES:
            continue
        zh_t, zh_s = FIXES[en]
        it["title_zh"] = zh_t
        it["summary_zh"] = zh_s
        it["translated"] = True
        it["method"] = "nllb+manual"
        titles[en] = zh_t
        summaries[en] = zh_s
        patched += 1
    dump_json(DATA, data)
    dump_json(T_OVER, titles)
    dump_json(S_OVER, summaries)
    print("已人工定稿", patched, "条")
    report.main()


if __name__ == "__main__":
    main()
