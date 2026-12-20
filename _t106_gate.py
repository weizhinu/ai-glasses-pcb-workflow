# -*- coding: utf-8 -*-
"""TASK-106 / v2.10.18 反哺闸门：版本/逐字一致/引用/脱敏/坑号 K127·K128/门禁43/基线终态与四件 md5。"""
import os, re, json, hashlib

R = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(R)
P = lambda *a: os.path.join(R, *a)
res = []

def chk(n, c, d=""):
    res.append((n, bool(c), str(d)))

def md5(f):
    return hashlib.md5(open(f, "rb").read()).hexdigest()

sk = open(P("skill", "SKILL.md"), encoding="utf-8").read()
chk("版本 v2.10.18", "version: 2.10.18" in sk)
chk("SKILL 参考份数 42=38 docs+4 prompts", "42 份：38 docs + 4 prompts" in sk)
chk("速查范围 K1~K128", "K1~K128+S1" in sk)
chk("K127/K128 补录版本", "K127~K128 于 v2.10.18 补录" in sk)
chk("速查含 K127 动作", "离线净空计算必须含 via" in sk)
chk("速查含 K128 动作", "bridge 未连先 `lceda-pro activate`" in sk)

body = open(P("docs", "86_布线质量债清理与离线净空漏过孔实录.md"), "rb").read()
rep = open(P("skill", "references", "89_布线质量债清理与离线净空漏过孔实录.md"), "rb").read()
chk("refs89 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("docs86 body_len=7962", len(body) == 7962, f"len={len(body)}")
chk("refs89 锚点源路径", "docs/86_布线质量债清理与离线净空漏过孔实录.md" in rep.decode("utf-8")[:400])

parts = sk.split("43. **布线质量债清理与离线净空漏过孔")
chk("SKILL 门禁43 存在", len(parts) == 2)
if len(parts) == 2:
    line43 = parts[1].split("\n")[0]
    for key in ["K127", "K128", "旧 `*_final_state.json`", "新会话实时读", "activate", "connected:false",
                "versionMatch", "origin:user", "via", "keepout", "SPAC=8mil", "批量 `modify`",
                "rebuildAllCopperRegions", "Safe Spacing", "逐段回退", "不放宽规则", "885→884",
                "5mil 59→57", "20mil 88→109", "8.84mil 80→52", "getNetlistFile", "逐脚 diff=0",
                "pcb_PrimitiveString.getAll()", "不动铜层", "不 push", "references/89.md"]:
        chk("门禁43 含 " + key, key in line43)

chk("SKILL 引用89", "references/89.md" in sk and "references/89_布线质量债清理与离线净空漏过孔实录.md" in sk)
chk("SKILL 证据行 TASK-106", "布线质量债清理与离线净空漏过孔（TASK-106" in sk)
chk("SKILL 反哺列表 89", "布线质量债清理与离线净空漏过孔反哺：`references/89" in sk)
chk("SKILL 阶段8 含门禁43", "按门禁 43（K127/K128，见 `references/89`）" in sk)
chk("SKILL 分工表含门禁43", "加宽/间距质量债清理（门禁 43" in sk)
chk("SKILL 门禁35~42仍在", all(k in sk for k in [
    "35. **打样前终审门禁与下单指导选择", "36. **免费打样券政策实时核查与领券选券指导",
    "37. **教学式指引可选性与熟悉平台者跳过", "38. **新手截图逐步指导与操作文字突出显示",
    "39. **免费券下单端限制与新手端登录提醒", "40. **下单端先问用户与电脑端推荐下单助手",
    "41. **打样 BOM 可采购性与换料封装适配", "42. **换封装改板与局部重布终验"]))
chk("SKILL 反哺列表89行未重复膨胀", sk.count("布线质量债清理与离线净空漏过孔反哺：") == 1)

r00 = open(P("skill", "references", "00_来源与版本清单.md"), encoding="utf-8").read()
chk("00 四十三节", "## 四十三、v2.10.18 新增辅助文件核对" in r00)
chk("00 refs89 条目", "89_布线质量债清理与离线净空漏过孔实录.md" in r00)
chk("00 参考份数42", "本版参考 42 份=38 docs+4 prompts" in r00)

r52 = open(P("skill", "references", "52_错误复盘防复发速查.md"), encoding="utf-8").read()
chk("52 K127", "| K127 |" in r52 and "门禁 43" in r52)
chk("52 K128", "| K128 |" in r52 and "activate" in r52)

led = open(os.path.join(ROOT, "中控", "错误复盘与防复发台账.md"), encoding="utf-8").read()
chk("台账范围 K1~K128", "K1~K128 + S1" in led)
chk("台账 K127", "| K127 |" in led)
chk("台账 K128", "| K128 |" in led)

ag = open(os.path.join(ROOT, "中控", "AGENTS.md"), encoding="utf-8").read()
chk("AGENTS §26", "## 26. 布线质量债清理与离线净空漏过孔" in ag)
for key in ["K127", "K128", "门禁 43", "activate", "逐段回退", "references/89", "docs/86"]:
    chk("AGENTS §26 含 " + key, key in ag)

# 工程实测数据（新会话终验输出，非瞬时读数）
V = "D:/lceda-pro/测试工程/_v17"
ver = json.load(open(os.path.join(V, "t106_final_verify.out.json"), encoding="utf-8"))["value"]
chk("终验 DRC passed/0", ver["drc"] == {"state": "passed", "total": 0})
chk("终验计数 51/254/884/87/2/3", ver["counts"] == {"comps": 51, "pads": 254, "lines": 884, "vias": 87, "pours": 2, "regions": 3})
chk("终验 5mil=57", ver["wc"]["5"] == 57)
chk("终验 20mil=109", ver["wc"]["20"] == 109)
chk("终验 8.84mil=52", ver["wc"]["8.84"] == 52)
chk("终验角度 other=0", ver["angle"]["other"] == 0)
chk("终验盘中孔0/铜层2", ver["inPadVia"] == 0 and ver["copperLayers"] == 2)
chk("终验 ERC 两页0 error", len(ver["erc"]) == 2 and all(e["total"] == 0 and e["error"] == 0 for e in ver["erc"]))
base = json.load(open(os.path.join(V, "t106_baseline.out.json"), encoding="utf-8"))["value"]
chk("基线 5mil=59", base["fiveCount"] == 59 and base["wc"]["5"] == 59)
chk("基线 20mil=88", base["wc"]["20"] == 88)
chk("基线 8.84mil=80", base["wc"]["8.84"] == 80)

# 脚本痕迹与备份
for fn in ["t106_baseline.js", "t106_clearance2.py", "t106_exec.js", "t106_exec_plan.json",
           "t106_rollback.js", "t106_rb_last.js", "t106_final_verify.js", "t106_export_tel.js",
           "t106_probe_silk.js"]:
    chk("脚本存在 " + fn, os.path.exists(os.path.join(V, fn)))
bak = os.path.join(V, "bak_before_task106_20261220_0946")
chk("改前备份目录存在", os.path.isdir(bak))
chk("备份 eprj3 md5", md5(os.path.join(bak, "AIGlasses_v2.eprj3")).startswith("4c8d145e"))
chk("备份 PCB2 md5", md5(os.path.join(bak, "pcb", "PCB2.epcb2")).startswith("15db2429"))

# 四件制造文件（改后 md5）
exp = P("projects", "ai_glasses_mainboard", "exports")
chk("BOM md5", md5(os.path.join(exp, "BOM.xlsx")).startswith("ded4c9ce"))
chk("Netlist md5", md5(os.path.join(exp, "Netlist.net")).startswith("018a3956"))
chk("Gerber md5", md5(os.path.join(exp, "Gerber.zip")).startswith("2269edd7"))
chk("5.tel md5 不变", md5(os.path.join(exp, "网表文件5.tel")).startswith("26044b2f"))
chk("用户可见 5.tel md5", md5(os.path.join(ROOT, "网表文件5.tel")).startswith("26044b2f"))
chk("用户可见新 Gerber md5", md5(os.path.join(ROOT, "AIGlasses_v17_Gerber_20261220.zip")).startswith("2269edd7"))
chk("旧 Gerber 归档仍在且md5旧", md5(os.path.join(ROOT, "AIGlasses_v17_Gerber_20261219.zip")).startswith("04461ca4"))

# 脱敏
for f in [P("docs", "86_布线质量债清理与离线净空漏过孔实录.md"),
          P("skill", "references", "89_布线质量债清理与离线净空漏过孔实录.md"),
          P("skill", "SKILL.md"),
          P("skill", "references", "00_来源与版本清单.md"),
          P("skill", "references", "52_错误复盘防复发速查.md")]:
    txt = open(f, encoding="utf-8").read()
    chk("脱敏 " + os.path.basename(f), not re.search(r"96969|weizhinu|ElJZX1BWQVAI", txt))

bad = [(n, d) for n, c, d in res if not c]
for n, c, d in res:
    print(("PASS " if c else "FAIL ") + n + (" | " + d if d else ""))
print(f"TOTAL {len(res)-len(bad)}/{len(res)} PASS  leak={len(bad)}")
raise SystemExit(0 if not bad else 1)
