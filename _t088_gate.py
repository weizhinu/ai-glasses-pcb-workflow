# -*- coding: utf-8 -*-
"""v2.10.6 反哺闸门：版本/逐字一致/引用/脱敏/坑号/门禁/重布后处置/v16 终态证据。"""
import os, re, hashlib, json
R = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(R, *a)
V16 = r"C:/Users/96969/Documents/LCEDA-Pro/projects/AIGlasses_v16"
V15 = r"C:/Users/96969/Documents/LCEDA-Pro/projects/AIGlasses_v15"
res = []
def chk(n, c, d=""):
    res.append((n, bool(c), d))
def md5(f):
    return hashlib.md5(open(f, "rb").read()).hexdigest()

sk = open(P("skill", "SKILL.md"), encoding="utf-8").read()
chk("版本 v2.10.6", "version: 2.10.6" in sk)
body = open(P("docs", "74_v16精修一轮实测与重布后处置实录.md"), "rb").read()
rep = open(P("skill", "references", "77_v16精修一轮实测与重布后处置实录.md"), "rb").read()
chk("refs77 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("docs74 body_len=12767", len(body) == 12767, f"len={len(body)}")
chk("SKILL 参考份数 30 份/26 docs", "30 份：26 docs + 4 prompts" in sk)
chk("SKILL 门禁31 重布后处置", "31. **重布后处置与新签核实证" in sk and "K112" in sk.split("31. **重布后处置与新签核实证")[1].split("\n")[0])
chk("SKILL 引用77", "references/77.md" in sk and "references/77_v16精修一轮实测与重布后处置实录.md" in sk)
chk("SKILL 速查 K1~K115", "K1~K115" in sk and "K112~K115 于 v2.10.6 补录" in sk)
chk("SKILL 证据行 TASK-088", "v16 精修一轮实测（TASK-088）" in sk)
chk("SKILL 门禁28/29/30仍在", "28. **布局评审先行与单次定稿" in sk and "29. **布线质量规范与量化复核" in sk and "30. **统筹批量与省算力" in sk)
chk("SKILL 参考列表 77", "v16 精修一轮实测与重布后处置反哺：`references/77" in sk)
l00 = open(P("skill", "references", "00_来源与版本清单.md"), encoding="utf-8").read()
chk("00清单第三十一节", "三十一、v2.10.6" in l00 and "77_v16精修一轮实测与重布后处置实录.md" in l00 and "body_len=12767" in l00)
leak = 0
for f in [P("docs", "74_v16精修一轮实测与重布后处置实录.md"),
          P("skill", "references", "77_v16精修一轮实测与重布后处置实录.md"),
          P("skill", "SKILL.md"), P("skill", "references", "52_错误复盘防复发速查.md"),
          P("skill", "references", "00_来源与版本清单.md"), P("..", "中控", "错误复盘与防复发台账.md")]:
    t = open(f, encoding="utf-8").read()
    leak += sum(t.count(x) for x in ["96969", "weizhinu", "薇薇"])
chk("脱敏零残留", leak == 0, f"leak={leak}")
ledger = open(P("..", "中控", "错误复盘与防复发台账.md"), encoding="utf-8").read()
quick = open(P("skill", "references", "52_错误复盘防复发速查.md"), encoding="utf-8").read()
chk("台账/速查 K112~K115 行齐", all(("| K%d |" % k) in ledger and ("| K%d |" % k) in quick for k in (112,113,114,115)))
chk("台账/速查 表头 K1~K115", "K1~K115" in ledger and "K1~K115" in quick)
chk("台账/速查 B 模式挂 K112~K115", "/K110/K111/K112/K113/K114/K115 |" in ledger and "/K110/K111/K112/K113/K114/K115 |" in quick)
nums = re.findall(r"^(\d+)\. \*\*", sk, re.M)
dups = [n for n in set(nums) if nums.count(n) > 1]
chk("门禁编号无重复", not dups and nums[-2:] == ["30", "31"], f"tail={nums[-4:]} dup={dups}")
d74 = body.decode("utf-8")
chk("docs74 关键事实", all(x in d74 for x in ["(735,1254)", "(310,1114)", "[5,6,7]", "864 线 86 孔", "DRC passed 0", "stub 0", "f6db0959", "40076d5a", "f2959198", "2.16→1.17", "1.75→1.42", "3.73→4.37", "K112~K115", "ULTRA_FAST", "AUTOROUTE_WORKER_FAILED", "网表文件5.tel", "丝印/钢网 DFM 未检"]))
chk("docs74 矛盾反馈", all(x in d74 for x in ["与刚立的 **K111", "每改一步", "推荐与处置", "打样下单/付款/签字/实物核对仍须用户本人"]))
# ---- v16 终态证据：工程/导出/审计 ----
try:
    chk("v16 工程eprj3 md5", md5(os.path.join(V16, "AIGlasses_v2.eprj3")) == "40076d5a3bb210decbfdd594fbdd8bd2")
    chk("v16 pcb2 md5", md5(os.path.join(V16, "pcb", "PCB2.epcb2")) == "f295919832eb38c6b0fec2ee8bf7edde")
    chk("仓库工程与v16一致", md5(P("projects", "ai_glasses_mainboard", "AIGlasses_v2.eprj3")) == md5(os.path.join(V16, "AIGlasses_v2.eprj3")) and md5(P("projects", "ai_glasses_mainboard", "pcb", "PCB2.epcb2")) == md5(os.path.join(V16, "pcb", "PCB2.epcb2")))
    ex = P("projects", "ai_glasses_mainboard", "exports")
    chk("导出BOM 9455 md5", os.path.getsize(os.path.join(ex, "BOM.xlsx")) == 9455 and md5(os.path.join(ex, "BOM.xlsx")).startswith("1197b606"))
    chk("导出Netlist 119951 md5", os.path.getsize(os.path.join(ex, "Netlist.net")) == 119951 and md5(os.path.join(ex, "Netlist.net")).startswith("97306eaf"))
    chk("导出Gerber 177822 md5", os.path.getsize(os.path.join(ex, "Gerber.zip")) == 177822 and md5(os.path.join(ex, "Gerber.zip")).startswith("964494b4"))
    chk("网表文件5.tel 54757 f6db0959", os.path.getsize(os.path.join(ex, "网表文件5.tel")) == 54757 and md5(os.path.join(ex, "网表文件5.tel")).startswith("f6db0959") and md5(os.path.join(ex, "网表文件5.tel")) == md5(os.path.join(ex, "网表文件4.tel")))
    chk("主目录 网表文件5.tel 同步", md5(P("..", "网表文件5.tel")) == md5(os.path.join(ex, "网表文件5.tel")))
    chk("v15 存档未动", md5(os.path.join(V15, "AIGlasses_v2.eprj3")) == "6e948940c01c169026c9cb198537fefc" and md5(os.path.join(V15, "pcb", "PCB2.epcb2")) == "a48ebd00585d5441543bd99e9fe399c1")
    aj = r"D:/lceda-pro/测试工程/_v16/audit_v16_FINAL.out.json"
    av = json.load(open(aj, encoding="utf-8"))["value"]
    chk("审计终态 51/262/864/86/2/3 DRC0", len(av["comps"])==51 and len(av["pads"])==262 and len(av["lines"])==864 and len(av["vias"])==86 and len(av["pours"])==2 and len(av.get("regions") or [])==3 and av["drc"]["state"]=="passed" and av["drc"]["total"]==0)
except Exception as e:
    chk("v16 证据读取", False, str(e))
print("==== gate v2.10.6 ====")
bad = 0
for n, c, d in res:
    print(("PASS " if c else "FAIL ") + n + ((" " + d) if d else ""))
    if not c: bad += 1
print("RESULT: %d/%d PASS, FAIL=%d" % (len(res)-bad, len(res), bad))
