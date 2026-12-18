# -*- coding: utf-8 -*-
"""TASK-090 / v2.10.8 反哺闸门：版本/逐字一致/引用/脱敏/坑号 K117/门禁33/DFM报告三处副本/v16 未动证据。"""
import os, re, hashlib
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
chk("版本 v2.10.8", "version: 2.10.8" in sk)
body = open(P("docs", "76_Gerber离线钢网丝印DFM实测实录.md"), "rb").read()
rep = open(P("skill", "references", "79_Gerber离线钢网丝印DFM实测实录.md"), "rb").read()
chk("refs79 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("docs76 body_len=6608", len(body) == 6608, f"len={len(body)}")
chk("SKILL 门禁33 Gerber DFM", "33. **Gerber 离线钢网/丝印 DFM 实测" in sk and "K117" in sk.split("33. **Gerber 离线钢网/丝印 DFM 实测")[1].split("\n")[0])
chk("SKILL 引用79", "references/79.md" in sk and "references/79_Gerber离线钢网丝印DFM实测实录.md" in sk)
chk("SKILL 速查 K1~K117", "K1~K117" in sk and "K117 于 v2.10.8 补录" in sk)
chk("SKILL 证据行 TASK-090", "Gerber 离线钢网/丝印 DFM 实测（TASK-090" in sk)
chk("SKILL 门禁28/29/30/31/32仍在", all(k in sk for k in ["28. **布局评审先行与单次定稿", "29. **布线质量规范与量化复核", "30. **统筹批量与省算力", "31. **重布后处置与新签核实证", "32. **安装孔螺丝规格与机械净空评估"]))
chk("SKILL 参考列表 79", "Gerber 离线钢网/丝印 DFM 实测反哺：`references/79" in sk)
l00 = open(P("skill", "references", "00_来源与版本清单.md"), encoding="utf-8").read()
chk("00清单第三十三节", "三十三、v2.10.8" in l00 and "79_Gerber离线钢网丝印DFM实测实录.md" in l00 and "body_len=6608" in l00)
l52 = open(P("skill", "references", "52_错误复盘防复发速查.md"), encoding="utf-8").read()
chk("52速查 K1~K117", "K1~K117" in l52 and "| K117 |" in l52 and "K115/K116/K117" in l52)
ledger = open(r"D:/项目开发/AI画PCB/中控/错误复盘与防复发台账.md", encoding="utf-8").read()
chk("台账 K1~K117", "K1~K117" in ledger and "| K117 |" in ledger and "K115/K116/K117" in ledger)
chk("台账嵌入门禁33", "SKILL 门禁 33 + references/79 + docs/76" in ledger)

# DFM 报告三处副本一致
dfm_paths = [
    P("projects", "ai_glasses_mainboard", "DFM实测报告_钢网与丝印.md"),
    os.path.join(V16, "DFM实测报告_钢网与丝印.md"),
    r"D:/项目开发/AI画PCB/DFM实测报告_钢网与丝印.md",
]
dfm_md5s = [md5(f) for f in dfm_paths]
chk("DFM报告三处 md5 一致 1110c516", len(set(dfm_md5s)) == 1 and dfm_md5s[0].startswith("1110c516"), str(dfm_md5s))
dfm = open(dfm_paths[0], encoding="utf-8").read()
chk("DFM报告含钢网PASS/丝印WARN", all(k in dfm for k in ["钢网", "漏印 0", "24 处", "3.94mil", "桥连"]))
chk("DFM数据json存在", os.path.getsize(P("projects", "ai_glasses_mainboard", "DFM实测数据.json")) > 100)

# v16 工程/导出未动（本轮纯离线实测）
chk("v16 PCB md5 f2959198", md5(os.path.join(V16, "pcb", "PCB2.epcb2")).startswith("f2959198"))
chk("v16 eprj3 md5 40076d5a", md5(os.path.join(V16, "AIGlasses_v2.eprj3")).startswith("40076d5a"))
chk("仓库 PCB md5 f2959198", md5(P("projects", "ai_glasses_mainboard", "pcb", "PCB2.epcb2")).startswith("f2959198"))
chk("5.tel md5 f6db0959", md5(P("projects", "ai_glasses_mainboard", "exports", "网表文件5.tel")).startswith("f6db0959"))
chk("v15 存档未动", md5(os.path.join(V15, "pcb", "PCB2.epcb2")).startswith("a48ebd00"))

# 脱敏 leak=0
leak = 0
for f in [P("docs", "76_Gerber离线钢网丝印DFM实测实录.md"),
          P("skill", "references", "79_Gerber离线钢网丝印DFM实测实录.md"),
          P("skill", "SKILL.md"),
          P("skill", "references", "00_来源与版本清单.md"),
          P("skill", "references", "52_错误复盘防复发速查.md"),
          dfm_paths[0]]:
    txt = open(f, encoding="utf-8", errors="ignore").read()
    for pat in [r"C:/Users/96969", r"C:\\Users\\96969", r"96969"]:
        for m in re.finditer(pat, txt):
            leak += 1
chk("脱敏 leak=0", leak == 0, f"leak={leak}")

ok = sum(1 for _, c, _ in res if c)
print("RESULT: %d/%d PASS, FAIL=%d" % (ok, len(res), len(res) - ok))
for n, c, d in res:
    if not c:
        print("  FAIL:", n, d)
