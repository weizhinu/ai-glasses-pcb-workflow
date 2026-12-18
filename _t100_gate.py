# -*- coding: utf-8 -*-
"""TASK-100 / v2.10.16 反哺闸门：版本/逐字一致/引用/脱敏/坑号 K125/门禁41/回复文件/不改板。"""
import os, re, hashlib

R = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(R, *a)
res = []

def chk(n, c, d=""):
    res.append((n, bool(c), d))

def md5(f):
    return hashlib.md5(open(f, "rb").read()).hexdigest()

sk = open(P("skill", "SKILL.md"), encoding="utf-8").read()
chk("版本 v2.10.16", "version: 2.10.16" in sk)
chk("SKILL 参考份数 40=36 docs+4 prompts", "40 份：36 docs + 4 prompts" in sk)

body = open(P("docs", "84_打样BOM可采购性与换料封装适配审查实录.md"), "rb").read()
rep = open(P("skill", "references", "87_打样BOM可采购性与换料封装适配审查实录.md"), "rb").read()
chk("refs87 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("docs84 body_len=10406", len(body) == 10406, f"len={len(body)}")

g41 = sk.split("41. **打样 BOM 可采购性与换料封装适配") if "41. **打样 BOM 可采购性与换料封装适配" in sk else []
chk("SKILL 门禁41 存在", len(g41) == 2)
if len(g41) == 2:
    line41 = g41[1].split("\n")[0]
    for key in ["K125", "C9900xxxxxx", "零售不可单独购买", "贴片库虚拟料", "props.Footprint", "PCB2.epcb2",
                "料号↔封装一致性", "C20745475", "换料必须实测封装，不认名字", "0805＝2.0×1.25mm",
                "CAP-SMD_L2.0-W1.3-FD", "不是钽电容", "CASE-C", "CIN/COUT≥4.7µF", "±1%",
                "阴极", "8A→5A", "手工焊口径下先判难焊件", "局部贴片/热风", "底面焊盘裸片",
                "工程变更", "须本人拍板", "一句话总建议", "门禁 35 终审 → **门禁 41**",
                "references/87", "不改导出物", "不下单不付款不签字"]:
        chk("门禁41 含 " + key, key in line41)
chk("SKILL 引用87", "references/87.md" in sk and "references/87_打样BOM可采购性与换料封装适配审查实录.md" in sk)
chk("SKILL 速查 K1~K125", "K1~K125" in sk and "K125 于 v2.10.16 补录" in sk)
chk("SKILL 证据行 TASK-100", "打样 BOM 可采购性与换料封装适配（TASK-100" in sk)
chk("SKILL 参考列表 87", "打样 BOM 可采购性与换料封装适配反哺：`references/87" in sk)
chk("SKILL 阶段8 含门禁41", "交付采购 BOM 或回复采购料号确认前必过门禁 41" in sk and "门禁 41（BOM 可采购性与换料封装适配" in sk)
chk("SKILL 分工表含门禁41", "交付采购前 BOM 可采购性与换料封装适配审查（门禁 41）" in sk)
chk("SKILL 门禁35-40仍在", all(k in sk for k in [
    "35. **打样前终审门禁与下单指导选择", "36. **免费打样券政策实时核查与领券选券指导",
    "37. **教学式指引可选性与熟悉平台者跳过", "38. **新手截图逐步指导与操作文字突出显示",
    "39. **免费券下单端限制与新手端登录提醒", "40. **下单端先问用户与电脑端推荐下单助手"]))
chk("SKILL 参考列表86行未重复膨胀", sk.count("下单端先问用户与电脑端推荐下单助手反哺：") == 1)

# 00 清单
z = open(P("skill", "references", "00_来源与版本清单.md"), encoding="utf-8").read()
chk("00 清单第四十一节", "## 四十一、v2.10.16 新增辅助文件核对" in z and "87_打样BOM可采购性与换料封装适配审查实录.md" in z)
chk("00 清单 K125/body_len", "K125" in z and "body_len=10406" in z)

# 52 速查
q = open(P("skill", "references", "52_错误复盘防复发速查.md"), encoding="utf-8").read()
chk("52 速查含 K125 行", "| K125 |" in q and "references/87" in q)
chk("52 速查 K1~K125", "K1~K125" in q)

# 台账
led = open(P("..", "中控", "错误复盘与防复发台账.md"), encoding="utf-8").read()
chk("台账含 K125 行", "| K125 |" in led and "references/87" in led)
chk("台账 K1~K125", "K1~K125" in led)

# AGENTS §24
ag = open(P("..", "中控", "AGENTS.md"), encoding="utf-8").read()
chk("AGENTS §24", "## 24. 打样 BOM 可采购性与换料封装适配" in ag and "门禁 41" in ag and "K125" in ag)

# 回复文件（采购侧）
rp = os.path.join("..", "..", "采购", "v16采购_料号问题_工程确认与最终建议.md")
chk("回复文件存在", os.path.exists(rp))
if os.path.exists(rp):
    rt = open(rp, encoding="utf-8").read()
    for k in ["Q-001", "Q-002", "Q-003", "Q-004", "Q-005", "Q-006", "依据（板上实测 + 电气/工艺核算）",
              "是否须本人拍板", "C2286", "C15850", "C25804", "C23186", "C910544", "C3001297", "C40877",
              "一句话总建议", "可直接回填原确认单第四节的表", "C7210"]:
        chk("回复文件含 " + k, k in rt)
    chk("回复文件不臆造留白", "待本人上机核" not in rt)

# 脱敏：不得出现本机账户名/个人标识
for f in [P("docs", "84_打样BOM可采购性与换料封装适配审查实录.md"),
          P("skill", "references", "87_打样BOM可采购性与换料封装适配审查实录.md"),
          P("skill", "SKILL.md")]:
    txt = open(f, encoding="utf-8").read()
    chk("脱敏 " + os.path.basename(f), not re.search(r"96969|weizhinu|ElJZX1BWQVAI", txt))

# 不改板：工程与导出物 md5 与登记值一致
exp = P("projects", "ai_glasses_mainboard", "exports")
expect = {
    "BOM.xlsx": "14160f25", "Netlist.net": "42d0994e", "网表文件5.tel": "9c7be84f", "Gerber.zip": "0fb709d2",
}
for fn, pref in expect.items():
    chk("导出物 md5 " + fn, md5(os.path.join(exp, fn)).startswith(pref), md5(os.path.join(exp, fn))[:8])
chk("PCB epcb2 工作区未变动(开工前 11:38 状态 7874e42f)", md5(P("projects", "ai_glasses_mainboard", "pcb", "PCB2.epcb2")).startswith("7874e42f"), md5(P("projects", "ai_glasses_mainboard", "pcb", "PCB2.epcb2"))[:8])

leak = sum(1 for n, c, _ in res if not c)
passed = sum(1 for _, c, _ in res if c)
for n, c, d in res:
    print(("PASS " if c else "FAIL ") + n + (" | " + d if d else ""))
print(f"TOTAL {passed}/{len(res)} PASS  leak={leak}")
raise SystemExit(0 if passed == len(res) else 1)
