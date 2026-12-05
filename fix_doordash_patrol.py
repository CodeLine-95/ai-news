# -*- coding: utf-8 -*-
"""本次巡检：修复 DoorDash 专名 NLLB 误译（杜达什/门达什 -> DoorDash）。
同时写入代码层覆盖表（随 git 发布）与 data 层覆盖表，回填数据文件。
"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

EN_TITLE = "Doordash confirms hackers used AI tools to breach customer data across four countries"
ZH_TITLE = "DoorDash 证实黑客利用 AI 工具窃取四个国家的客户数据"
ZH_SUMMARY = (
    "DoorDash 披露一起数据泄露事件：黑客利用 AI 工具访问了美国、加拿大、"
    "澳大利亚和新西兰的用户数据。姓名、电子邮箱和收货地址被泄露，但支付数据"
    "未受影响，该公司表示。DoorDash 计划扩大其自研 AI 驱动的漏洞扫描范围。"
)

# 1) 代码层覆盖表 manual_overrides.py：在 TITLE_OVERRIDES / SUMMARY_OVERRIDES 末尾追加
mo_path = os.path.join(BASE, "manual_overrides.py")
with open(mo_path, "r", encoding="utf-8") as f:
    mo = f.read()

title_add = "    %r: %r,\n" % (EN_TITLE, ZH_TITLE)
summ_add = "    %r: %r,\n" % (EN_TITLE, ZH_SUMMARY)

# 定位两个字典的收尾大括号（TITLE_OVERRIDES 先结束，SUMMARY_OVERRIDES 后结束）
t_start = mo.index("TITLE_OVERRIDES = {")
t_end = mo.index("\n}", t_start)
s_start = mo.index("SUMMARY_OVERRIDES = {")
s_end = mo.index("\n}", s_start)

if EN_TITLE not in mo:
    # 先插摘要字典（位置靠后），再插标题字典，避免索引位移
    mo = mo[:s_end] + "\n" + summ_add.rstrip("\n") + mo[s_end:]
    mo = mo[:t_end] + "\n" + title_add.rstrip("\n") + mo[t_end:]
    with open(mo_path, "w", encoding="utf-8") as f:
        f.write(mo)
    print("[override] 代码层manual_overrides.py 已追加标题+摘要")
else:
    print("[override] 代码层已存在，跳过")

# 2) data 层 JSON 覆盖表
for fname, value in [
    ("data/titles_override.json", ZH_TITLE),
    ("data/summaries_override.json", ZH_SUMMARY),
]:
    p = os.path.join(BASE, fname)
    with open(p, "r", encoding="utf-8") as f:
        obj = json.load(f)
    obj[EN_TITLE] = value
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print("[override] %s 已更新" % fname)

# 3) 回填 data/news.json
data_path = os.path.join(BASE, "data/news.json")
with open(data_path, "r", encoding="utf-8") as f:
    data = json.load(f)
items = data.get("items", [])
applied = 0
for it in items:
    if (it.get("title") or "").strip() == EN_TITLE:
        it["title_zh"] = ZH_TITLE
        it["summary_zh"] = ZH_SUMMARY
        it["translated"] = True
        it["method"] = "nllb+manual"
        applied += 1
with open(data_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("[data] 回填条目数:", applied)
