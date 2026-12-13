# -*- coding: utf-8 -*-
"""2026-12-13 12:00 例行巡检修复脚本（确定性，不加载模型）。

将本轮 12:00 整点抓取的 3 条新增 + 1 条存量硬伤的人工定稿合并进三层覆盖表：
  1) data/titles_override.json、data/summaries_override.json（data 层）
  2) manual_overrides.py（代码层，随发布生效，防止部署端持久卷回退）
随后回填 data/news.json 并重建摘要报告。

硬伤：
  - 11:17 Marktechpost GPT-6.3 Astra：标题「67.3%的相同价格」（at Same Price 误译为
    「以相同价格」语义崩坏）、「封闭重量」「染色扩展」「自主托管」等机翻硬伤。
  - 10:41 Marktechpost Cloudflare Clef 2：Workers AI→「工人人工智能」（产品名误译）、
    typed answers→「打票的答案」、65,536-token→「65,536 代码文本」。
  - 10:27 Unite.AI LG Display Real Face：标题「实际面孔的 LG 显示器将软件驱动表达式
    添加到人体中」整体语义崩坏（Real Face 为产品名、humanoids 为「人形机器人」）。
  - 09:23 Unite.AI Hi3D（存量）：摘要出现俄语残留「реле」（应为「浮雕效果 reliefs」）。
"""
import json
import os
import re

import report
import translate

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
OVERRIDE_FILE = os.path.join(BASE, "data", "titles_override.json")
SUMMARY_OVERRIDE_FILE = os.path.join(BASE, "data", "summaries_override.json")
CODE_OVERRIDE_FILE = os.path.join(BASE, "manual_overrides.py")

FIXES = {
    "OpenAI Releases GPT-6.3 Astra: 67.3% on Terminal-Bench 4.1 at Same Price": {
        "title_zh": "OpenAI 发布 GPT-6.3 Astra：以相同 API 价格实现 Terminal-Bench 4.1 上 67.3% 的成绩",
        "summary_zh": (
            "OpenAI 发布了 GPT-6.3 Astra——面向编程、视觉设计与专业工作的新旗舰模型。"
            "作为闭源权重模型，它以与 GPT-6.2 Astra 相同的 API 价格接替后者，已在 ChatGPT、"
            "Codex 和 API 中以 gpt-6.3-astra 名称提供。对开发者而言最主要的变化是持久推理模式："
            "该模式可让模型连续处理同一个问题最长 24 小时。可通过 GPULeaderboard.com 的 Chrome "
            "扩展查看部署选项与规格。要点速览——规模：105 万 token 上下文窗口（最大输入 922K、"
            "最大输出 128K）；运行方式：仅限 OpenAI 云端（ChatGPT、Codex、API），闭源权重，"
            "不支持自托管，也没有量化版本；性能：在 OpenAI 对比表中，对 Opus 5.5、Fable 5.2 与 "
            "Gemini 4 Neon 的 9 项基准里领先 7 项；最佳成绩：Vals Code Migration v1.1 上 89.6%"
            "（Fable 5.2 为 85.8%）。"
        ),
    },
    "Cloudflare Releases Clef 2, an Open-Weight Decision Model on Workers AI": {
        "title_zh": "Cloudflare 在 Workers AI 上发布开放权重决策模型 Clef 2",
        "summary_zh": (
            "Cloudflare 发布了 Clef 2——其开放权重决策模型的第二代。该模型已在 Workers AI "
            "上线，标识为 @cf/cloudflare/clef-2，采用 Apache 2.0 许可，权重已在 Hugging Face "
            "提供。开发者可获得类型化、可被代码直接分支处理的答案，准确率高于初代 Clef。"
            "可通过 GPULeaderboard.com 的 Chrome 扩展查看部署选项与规格。要点速览——规模："
            "据 Hugging Face 列表显示总参数 570 亿，活跃参数未披露；Workers AI 上上下文长度"
            "为 65,536 token；运行方式：Cloudflare 托管的 Workers AI，或通过 Transformers / "
            "vLLM 在自有 CUDA GPU 上运行；显存需求未披露，社区已有量化版本；性能："
            "在 Cloudflare 自建对比表中与 6 个模型对比，12 项决策基准里 9 项排名第一；"
            "最佳成绩：PhishNChips 准确率 99.8，而 Baseten Bison 1 为 98.1。"
        ),
    },
    "LG Display’s Real Face Adds Software-Driven Expressions to Humanoids": {
        "title_zh": "LG Display 的 Real Face 为人形机器人带来软件驱动的面部表情",
        "summary_zh": (
            "LG Display 将在 CES 2027（2027 年 1 月于拉斯维加斯举行）展示一款人形机器人面部"
            "方案，通过软件控制的表情与眼神交流让交互更自然。在 2026 年 12 月 13 日的公告中，"
            "该公司将 Real Face Display 称为全球首个专为人形机器人设计的显示解决方案；"
            "该产品获得了 CES 2027 机器人领域创新奖。"
        ),
    },
    "Hi3D Review: I Turned My Running Shoe Into a 3D Model": {
        "title_zh": "Hi3D 评测：我把跑步鞋变成了 3D 模型",
        "summary_zh": (
            "你有一台 3D 打印机、一张心爱物品的照片，却完全不会用 Blender。自己学习建模可能"
            "要花上几周，而为每个小想法付费请 3D 艺术家并不现实。这正是 Hi3D 想要填补的空白。"
            "它是一个围绕 3D 打印构建的 AI 3D 物体生成器：上传一张图片，Hi3D 就会生成一个带"
            "纹理的模型，可直接送入切片软件。它甚至支持多色打印和浮雕效果。所以我亲自试了试。"
        ),
    },
}


def _load(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception:
                pass
    return dict(default)


def _upsert_code_overrides(path, title_map, summary_map):
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()

    def insert_into_block(src, var_name, mapping):
        m = re.search(r"^%s = \{$" % re.escape(var_name), src, re.M)
        if not m:
            raise RuntimeError("未找到字典 %s" % var_name)
        close = re.search(r"^\}$", src[m.end():], re.M)
        if not close:
            raise RuntimeError("未找到字典闭合 %s" % var_name)
        close_pos = m.end() + close.start()
        additions = ["    %r: %r," % (k, v) for k, v in mapping.items()]
        return src[:close_pos] + "\n".join(additions) + "\n" + src[close_pos:]

    src = insert_into_block(src, "TITLE_OVERRIDES", title_map)
    src = insert_into_block(src, "SUMMARY_OVERRIDES", summary_map)
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)


def _code_keys(path, var_name):
    import ast
    with open(path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == var_name:
                    try:
                        return set(ast.literal_eval(node.value).keys())
                    except Exception:
                        return set()
    return set()


def main():
    titles = _load(OVERRIDE_FILE, {})
    summaries = _load(SUMMARY_OVERRIDE_FILE, {})

    title_map = {k: v["title_zh"] for k, v in FIXES.items()}
    summary_map = {k: v["summary_zh"] for k, v in FIXES.items()}

    new_t = {k: v for k, v in title_map.items() if titles.get(k) != v}
    new_s = {k: v for k, v in summary_map.items() if summaries.get(k) != v}

    titles.update(new_t)
    summaries.update(new_s)
    with open(OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(titles, f, ensure_ascii=False, indent=1)
    with open(SUMMARY_OVERRIDE_FILE, "w", encoding="utf-8") as f:
        json.dump(summaries, f, ensure_ascii=False, indent=1)

    code_t = {k: v for k, v in new_t.items() if k not in _code_keys(CODE_OVERRIDE_FILE, "TITLE_OVERRIDES")}
    code_s = {k: v for k, v in new_s.items() if k not in _code_keys(CODE_OVERRIDE_FILE, "SUMMARY_OVERRIDES")}
    if code_t or code_s:
        _upsert_code_overrides(CODE_OVERRIDE_FILE, code_t, code_s)

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("items", [])
    applied_t = applied_s = 0
    for it in items:
        en = (it.get("title") or "").strip()
        if not en or en not in FIXES:
            continue
        fix = FIXES[en]
        v = translate._fix_cjk_latin_spacing(fix["title_zh"])
        if it.get("title_zh") != v:
            it["title_zh"] = v
            it["translated"] = True
            it["method"] = "manual"
            applied_t += 1
        v = translate._fix_cjk_latin_spacing(fix["summary_zh"])
        if it.get("summary_zh") != v:
            it["summary_zh"] = v
            it["translated"] = True
            it["method"] = "manual"
            applied_s += 1

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    report.main()

    print("新增标题定稿:", len(new_t), "新增摘要定稿:", len(new_s))
    print("回填标题:", applied_t, "回填摘要:", applied_s)
    print("代码层新增:", len(code_t), len(code_s))


if __name__ == "__main__":
    main()
