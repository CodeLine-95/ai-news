# -*- coding: utf-8 -*-
"""2026-12-10 09:00 巡检：整点抓取新入库 6 条机翻硬伤定稿。

硬伤类型：
1) 专名误译：Broadcom->广播公司、Qwen/LLM->法律法学院、Nvidia->Nvidia(保留)、
   Datasette->数据组/数据区。
2) 术语与数字误译：Wall Street target of $3->3.9 美元目标、neocloud->新云问题、
   GGUF/API 端点被误译。
3) 病句：多条标题语义走样、摘要丢信息。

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
    ("cb50512db67346fb9df80b3a47df2a21",
     "博通 AI 芯片收入同比增长 245%，半导体业务引领增长",
     "博通（Broadcom）公布，截至 2026 年 11 月 1 日的第四财季 AI 半导体收入为 223 亿美元，同比增长 245%，并预计 2027 财年第一季度收入为 260 亿美元。在 2026 年 12 月 9 日发布的财报中，AI 热潮推动该季度总收入增长 97% 至 354 亿美元。AI 芯片重塑收入结构：半导体解决方案业务收入增长 140% 至 265 亿美元，占季度销售额的 75%，高于一年前的 61%。"),
    ("ed9fee85753e7eb56e550b1a6b0caacf",
     "AI 芯片销量激增 245%，博通业绩与营收再超预期",
     "芯片制造商博通（Broadcom Inc.）第四季度业绩与营收均超预期，并对当期给出强劲指引，盘后股价走高。公司报告，剔除股权激励等部分成本前的每股收益为 3.91 美元，轻松超过华尔街 3 美元的预期。"),
    ("bc569b2f268db1a031e18a92b5e65264",
     "英伟达发布一系列关于自身业务问题的新警告",
     "英伟达（Nvidia）最新的 10-Q 季度报告充斥着对自身业务问题的警示与承认，问题涵盖出口合规、中国销售以及「新云」（neocloud）算力服务商的困境。"),
    ("1dfbd6e29cc55c85f2ff9267e03ec5f0",
     "在 Datasette 中运行 Qwen 等本地大模型分析数据、构建定制应用（Advent 第 9 天）",
     "datasette-llama-server 是 Datasette 的全新插件，它利用 llama.cpp 的 llama-server 子进程提供本地模型服务，随后可通过 Datasette Agent 进行提示调用。视频中，作者演示了该插件同时运行 Qwen 3.5 4B（2.7 GB）与 Qwen 4 35B-A3B（58.8 GB），在 Datasette 中探索数据、回答问题，甚至借助 Datasette Apps 构建定制仪表板。由于这些均为本地模型，只要模型文件已安装，整个流程完全可以离线运行。"),
    ("c425ccccd73998e45bbece426b8386a1",
     "datasette-llama-server-mac 1.1.1a0 发布",
     "发布：datasette-llama-server-mac 1.1.1a0。这个小巧的插件打包了 llama.cpp 项目最新编译的 macOS 版 llama-server 二进制文件——作者制作它是为了在演示视频中加入一条 uvx 单行命令（uvx --with datasette-llama-server-mac --with datasette-apps --with datasette-agent datasette --root --internal internal.db），只需一条命令即可启动可用的 Datasette + Datasette Agent + llama-server 组合。在 Mac 上运行该命令，将启动一个使用内置 llama-server 二进制文件的 Datasette 服务，并提供安装与运行本地模型的界面。"),
    ("cd9a8dd5ba18a62d132b2c795e0369fe",
     "datasette-llama-server 0.1a0 发布",
     "发布：datasette-llama-server 0.1a0。来自 llama.cpp 项目的 llama-server 二进制文件堪称瑰宝——它可以通过与 OpenAI 兼容的 API（包括 chat completion 与 responses 两种接口）提供 Hugging Face 上任意 GGUF 模型的服务，还附带简洁的 JavaScript 界面。该服务器还提供用于加载新模型和检查服务器状态的 HTTP API 端点，这促成了这款新的 Datasette 插件。安装 datasette-llama-server 后，Datasette 会新增一个页面，用于管理 llama-server 子进程，包括选择要加载的模型，甚至直接从 Hugging Face 安装新模型。最新一期 Datasette Advent 日历视频中提供了该插件的完整演示。"),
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
    print("[OK] 09:00 定稿 %d 条；覆盖表 标题=%d 摘要=%d；news.json=%d 条"
          % (ok, len(titles), len(summaries), len(news["items"])))

    report.main()
    print("[OK] 报告已重生成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
