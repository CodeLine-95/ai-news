# -*- coding: utf-8 -*-
"""2026-12-07 20:00 例行巡检：补跑本轮新增 8 条 NLLB 机翻硬伤人工定稿。

流程：把人工定稿写入 titles_override.json / summaries_override.json（持久权威表），
再直接回填到 data/news.json 当前条目，保证数据文件与覆盖表一致。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
NEWS = os.path.join(DATA, "news.json")
T_JSON = os.path.join(DATA, "titles_override.json")
S_JSON = os.path.join(DATA, "summaries_override.json")

TITLE_FIX = {
    "Podcast: Object Capabilities for AI Agents: Preventing Credential Leaks in Agentic Runtimes":
        "播客：AI 智能体的对象能力机制——防止智能体运行时中的凭证泄露",
    "OpenAI’s chief scientist: “We must establish a stopping point”":
        "OpenAI 首席科学家：「我们必须设定一个停止点」",
    "Tensor Starts Robocar Production for Owners and Robotaxi Fleets":
        "Tensor 启动 Robocar 量产，面向私人车主与 Robotaxi 车队",
    "Investor Marc Ganzi blasts Germany's 50 percent renewable rule for data centers while warning the US grid is tapped out":
        "投资者马克·甘齐抨击德国数据中心 50% 可再生能源规定，并警告美国电网已不堪重负",
    "Koç Holding Signs Güntner Deal to Expand Into AI Data Center Cooling":
        "Koç 控股签署 Güntner 交易，进军 AI 数据中心冷却领域",
    "Bloomsbury Receives First Payment in Anthropic Copyright Settlement":
        "布卢姆斯伯里收到 Anthropic 版权和解首笔付款",
    "JD.com Launches JoyAI Beta to Handle Shopping, Travel and Daily Tasks":
        "京东推出 JoyAI 测试版，处理购物、旅行与日常事务",
    "China Telecom Opens Hong Kong AI Data Center With Over 100 MW Planned":
        "中国电信启用香港 AI 数据中心，规划容量逾 100 兆瓦",
    "Red Hat and Nvidia’s OpenShell puts AI agents on a deny-by-default leash":
        "红帽与 NVIDIA 的 OpenShell 为 AI 智能体套上「默认拒绝」的缰绳",
}

SUMMARY_FIX = {
    "Podcast: Object Capabilities for AI Agents: Preventing Credential Leaks in Agentic Runtimes":
        "在这期播客中，来自 Edera 的 Ariadne Conill 与 Kavitha Daula 详解了基于对象能力的限权机制（OCAP）如何简化隔离：它把权限直接附加到可转移的能力对象上，而非授予广泛的环境权限。对于 AI 智能体工作负载，该机制可防止由提示注入引发的凭证泄露（如 OAuth 2 令牌）。",
    "OpenAI’s chief scientist: “We must establish a stopping point”":
        "每次与 OpenAI 首席科学家 Jakub Pachocki 交谈，他都比上一次更担忧未来。上周二他告诉我：「我最担心的情形是我们进入一场 AI 军备竞赛。我担心不受约束的发展会导致系统总体上比人类更聪明，而人类无法真正掌控。」多年来，AI 进步之快可能很快超越人类智能、超出我们的控制能力，一直是 AI 安全圈的隐忧。今年夏天这一议题骤然升温：Pachocki 的雇主 OpenAI 与其对手 Anthropic 过去数月都发布了一系列博客文章回应这些担忧。Pachocki 向来避开聚光灯，极少接受采访。",
    "Tensor Starts Robocar Production for Owners and Robotaxi Fleets":
        "Tensor 于 2026 年 12 月 7 日宣布，其 Robocar 的量产已于 2026 年 11 月 28 日启动，首批达到量产标准的车辆驶出 VinFast 位于越南海防的工厂。客户交付预计 2027 年初在阿联酋启动，随后是美国与欧盟。这款 L4 级车型面向私人车主与 Robotaxi 车队设计，可在获批区域内实现无人监督驾驶。",
    "Investor Marc Ganzi blasts Germany's 50 percent renewable rule for data centers while warning the US grid is tapped out":
        "DigitalBridge 首席执行官马克·甘齐（Marc Ganzi）估计全球 AI 基础设施市场规模达 42 万亿美元，并警告美国最早将在 2027 年面临约 20 吉瓦的电力缺口。在批评各国抵制数据中心时，德国也遭波及——甘齐用「只有一条腿的赛跑者」来形容该国的可再生能源强制规定。",
    "Koç Holding Signs Güntner Deal to Expand Into AI Data Center Cooling":
        "Koç 控股于 2026 年 12 月 7 日宣布，已与 A-HEAT Allied Heat Exchange Technology AG 签署协议，以总计 16.85 亿欧元的股权估值收购德国 Güntner 集团的间接 75% 股权。随着 AI 驱动的数据中心扩张推高冷却与热交换系统需求，这笔交易将使这家土耳其工业集团进入该领域。Güntner 现所有者 A-HEAT 将保留 25% 股份。",
    "Bloomsbury Receives First Payment in Anthropic Copyright Settlement":
        "布卢姆斯伯里出版社于 2026 年 12 月 7 日宣布，已收到 Bartz 等人诉 Anthropic PBC 版权集体诉讼和解的首笔付款，金额 720 万英镑（930 万美元）。公司仍参与和解管理程序，等待后续付款。布卢姆斯伯里称，美国加州北区联邦地区法院已裁定 Anthropic 因下载盗版书籍以建立和维护中央图书馆而承担责任。",
    "JD.com Launches JoyAI Beta to Handle Shopping, Travel and Daily Tasks":
        "京东于 2026 年 12 月 7 日宣布 JoyAI 开启测试，推出一款可处理购物、旅行、家政与健康检查等请求的个人 AI 智能体。该产品通过打通各项服务来落实这些请求——从寻找选项到完成预订与购买并跟进后续，购买环节会要求用户确认。JoyAI 由京东提供支持。",
    "China Telecom Opens Hong Kong AI Data Center With Over 100 MW Planned":
        "中国电信于 2026 年 12 月 7 日正式启用香港 AI 数据中心，称其为公司在中国大陆以外首个大型自建 AI 数据中心。规划总容量超过 100 兆瓦——这是建设规模而非已投运容量，该设施面向大型 AI 模型训练、高性能计算托管以及出海扩张的企业。",
    "Red Hat and Nvidia’s OpenShell puts AI agents on a deny-by-default leash":
        "提示注入攻击与隐蔽的数据外泄，已让 AI 智能体安全从理论上的担忧变成迫在眉睫的企业难题。随着智能体从开发者的笔记本电脑走向数据中心，企业需要既能提供护栏、又不剥夺智能体实用性的方案。Red Hat 与 NVIDIA 两家公司。",
}


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main():
    titles = load(T_JSON)
    summaries = load(S_JSON)
    titles.update(TITLE_FIX)
    summaries.update(SUMMARY_FIX)
    save(T_JSON, titles)
    save(S_JSON, summaries)

    with open(NEWS, encoding="utf-8") as f:
        data = json.load(f)
    applied = 0
    for it in data.get("items", []):
        en = (it.get("title") or "").strip()
        if en in TITLE_FIX:
            it["title_zh"] = TITLE_FIX[en]
            it["summary_zh"] = SUMMARY_FIX[en]
            it["translated"] = True
            applied += 1
    with open(NEWS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("定稿并回填条目:", applied)
    print("覆盖表 titles/summaries:", len(titles), len(summaries))


if __name__ == "__main__":
    main()
