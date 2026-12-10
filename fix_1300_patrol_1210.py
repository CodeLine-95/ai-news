# -*- coding: utf-8 -*-
"""2026-12-10 13:00 例行巡检：定稿本轮新增 1 条 NLLB 机翻硬伤。

Marktechpost「MiniMax 开源 MFlashKV」：标题语病（"这是一款…开源 MFlashKV，在 HBM 速度的…"）；
摘要把 sparse attention 误译为「很少的关注」、paper testbed 误译为「纸质试验床」、
2-layer lookahead 误译为「2 层视角头」、read/write engine 误译为「阅读和写作引擎」。

定稿后同步三层：news.json + titles/summaries_override.json +
manual_overrides.py（由 scripts/regen_overrides.py 从 JSON 表重新生成）。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data", "news.json")
T_JSON = os.path.join(BASE, "data", "titles_override.json")
S_JSON = os.path.join(BASE, "data", "summaries_override.json")

FINAL = {
    "MiniMax Open-Sources MFlashKV, an SSD KV Cache Engine at HBM Speed": {
        "title": "MiniMax 开源 MFlashKV：以 HBM 速度运行的 SSD KV 缓存引擎",
        "summary": "MiniMax 开源了 MFlashKV——支撑其 MiniMax-M4 服务栈的 SSD KV 缓存引擎。MFlashKV 采用模型与存储协同设计，通过 GPU HBM 加 NVMe SSD 提供稀疏注意力服务，无需为主机 DRAM 中的 KV 缓存单独设置分层。此次开源的代码是采用 MIT 许可证的 GPU 驱动 NVMe 读写引擎。要点速览——内容：为 3 万亿参数级的 MiniMax-M4（68 层）提供服务基础设施，在平均 11.44 万 token 的提示词上测试。运行环境：Hopper 或更新 GPU，配 RoCEv2 网卡（DOCA GPUNetIO 3.4），或华为昇腾 950 AIV；需要专用 NVMe SSD。论文测试环境：4 个节点共 32 块 SSD。性能：KV 可容纳于 HBM 时达到与全 HBM 相当的吞吐量，随后继续在 SSD 上扩展。最佳表现：在 25 毫秒中位 TPOT 目标下达到每秒 5.38 万 token，是全 HBM 的 1.39 倍。不足：需要重新训练模型；未经训练的 2 层前瞻机制会使 RULER-32K 多键准确率从 81.8% 降至 70.2%。",
    },
}


def main():
    for path, key in ((T_JSON, "title"), (S_JSON, "summary")):
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        changed = 0
        for en, vals in FINAL.items():
            if d.get(en) != vals[key]:
                d[en] = vals[key]
                changed += 1
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print("[fix_1300] 覆盖表 %s 改动 %d 条" % (os.path.basename(path), changed))

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    changed = 0
    for it in data["items"]:
        en = it.get("title", "")
        if en in FINAL:
            if it.get("title_zh") != FINAL[en]["title"]:
                it["title_zh"] = FINAL[en]["title"]
                changed += 1
            if it.get("summary_zh") != FINAL[en]["summary"]:
                it["summary_zh"] = FINAL[en]["summary"]
                changed += 1
            it["method"] = "manual"
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("[fix_1300] news.json 回写 %d 处" % changed)


if __name__ == "__main__":
    main()
