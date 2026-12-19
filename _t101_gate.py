# -*- coding: utf-8 -*-
"""TASK-101 / v2.10.17 反哺闸门：版本/逐字一致/引用/脱敏/坑号 K126/门禁42/改板终态与导出物 md5。"""
import os, re, hashlib

R = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(R, *a)
res = []

def chk(n, c, d=""):
    res.append((n, bool(c), d))

def md5(f):
    return hashlib.md5(open(f, "rb").read()).hexdigest()

sk = open(P("skill", "SKILL.md"), encoding="utf-8").read()
chk("版本 v2.10.17", "version: 2.10.17" in sk)
chk("SKILL 参考份数 41=37 docs+4 prompts", "41 份：37 docs + 4 prompts" in sk)

body = open(P("docs", "85_换封装改板与局部重布终验实录.md"), "rb").read()
rep = open(P("skill", "references", "88_换封装改板与局部重布终验实录.md"), "rb").read()
chk("refs88 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("docs85 body_len=13630", len(body) == 13630, f"len={len(body)}")

g42 = sk.split("42. **换封装改板与局部重布终验") if "42. **换封装改板与局部重布终验" in sk else []
chk("SKILL 门禁42 存在", len(g42) == 2)
if len(g42) == 2:
    line42 = g42[1].split("\n")[0]
    for key in ["K126", "importChanges", "309.8,-433.6", "离线扫描选落点", "pcb_PrimitiveComponent.modify",
                "整网删铜", "132 线 21 孔", "startAutoRouting", "不回退旧版走线", "单网 keep",
                "getAutoJobStatus", "字符串", "5mil", "10mil", "颈缩", "附带改", "新开会话",
                "ERC", "数组", "md5", "BOM xlsx 时间戳", "references/88", "红线", "不 push"]:
        chk("门禁42 含 " + key, key in line42)
chk("SKILL 引用88", "references/88.md" in sk and "references/88_换封装改板与局部重布终验实录.md" in sk)
chk("SKILL 速查 K1~K126", "K1~K126+S1" in sk and "K126 于 v2.10.17 补录" in sk)
chk("SKILL 证据行 TASK-101", "换封装改板与局部重布终验（TASK-101" in sk)
chk("SKILL 参考列表 88", "换封装改板与局部重布终验反哺：`references/88" in sk)
chk("SKILL 阶段8 含门禁42", "交付前必过门禁 42（K126，见 `references/88`）" in sk)
chk("SKILL 分工表含门禁42", "线宽颈缩→新会话终验（门禁 42）" in sk)
chk("SKILL 门禁35-41仍在", all(k in sk for k in [
    "35. **打样前终审门禁与下单指导选择", "36. **免费打样券政策实时核查与领券选券指导",
    "37. **教学式指引可选性与熟悉平台者跳过", "38. **新手截图逐步指导与操作文字突出显示",
    "39. **免费券下单端限制与新手端登录提醒", "40. **下单端先问用户与电脑端推荐下单助手",
    "41. **打样 BOM 可采购性与换料封装适配"]))
chk("SKILL 参考列表88行未重复膨胀", sk.count("换封装改板与局部重布终验反哺：") == 1)

# 00 清单
z = open(P("skill", "references", "00_来源与版本清单.md"), encoding="utf-8").read()
chk("00 清单第四十二节", "## 四十二、v2.10.17 新增辅助文件核对" in z and "88_换封装改板与局部重布终验实录.md" in z)
chk("00 清单 K126/body_len", "K126" in z and "body_len=13630" in z)

# 52 速查
q = open(P("skill", "references", "52_错误复盘防复发速查.md"), encoding="utf-8").read()
chk("52 速查含 K126 行", "| K126 |" in q and "references/88" in q)
chk("52 速查 K1~K126", "K1~K126 + S1" in q)

# 台账
led = open(P("..", "中控", "错误复盘与防复发台账.md"), encoding="utf-8").read()
chk("台账含 K126 行", "| K126 |" in led and "references/88" in led)
chk("台账 K1~K126", "K1~K126 + S1" in led)

# AGENTS §25
ag = open(P("..", "中控", "AGENTS.md"), encoding="utf-8").read()
chk("AGENTS §25", "## 25. 换封装改板与局部重布终验（门禁 42，K126" in ag and "门禁 42" in ag and "K126" in ag)

# 脱敏
for f in [P("docs", "85_换封装改板与局部重布终验实录.md"),
          P("skill", "references", "88_换封装改板与局部重布终验实录.md"),
          P("skill", "SKILL.md"),
          P("skill", "references", "00_来源与版本清单.md"),
          P("skill", "references", "52_错误复盘防复发速查.md")]:
    txt = open(f, encoding="utf-8").read()
    chk("脱敏 " + os.path.basename(f), not re.search(r"96969|weizhinu|ElJZX1BWQVAI", txt))

# 终态工程与导出物 md5（v17 终态）
base = P("projects", "ai_glasses_mainboard")
expect = {
    "AIGlasses_v2.eprj3": "4c8d145e",
    os.path.join("pcb", "PCB2.epcb2"): "15db2429",
    os.path.join("sch", "Schematic2", "P1.esch2"): "02a3b2ea",
    os.path.join("exports", "BOM.xlsx"): "0205d837",
    os.path.join("exports", "Netlist.net"): "902b9917",
    os.path.join("exports", "Gerber.zip"): "04461ca4",
    os.path.join("exports", "网表文件5.tel"): "26044b2f",
}
for fn, pref in expect.items():
    the = md5(os.path.join(base, fn))
    chk("终态 md5 " + os.path.basename(fn), the.startswith(pref), the[:8])

# 对比：v16 旧导出物 md5 应已不再等于工作区（证明确实改过）
chk("BOM 已非 v16 旧版", not md5(os.path.join(base, "exports", "BOM.xlsx")).startswith("14160f25"))
chk("Gerber 已非 v16 旧版", not md5(os.path.join(base, "exports", "Gerber.zip")).startswith("0fb709d2"))

leak = sum(1 for n, c, _ in res if not c)
passed = sum(1 for _, c, _ in res if c)
for n, c, d in res:
    print(("PASS " if c else "FAIL ") + n + (" | " + d if d else ""))
print(f"TOTAL {passed}/{len(res)} PASS  leak={leak}")
raise SystemExit(0 if passed == len(res) else 1)
