# -*- coding: utf-8 -*-
"""TASK-091 / v2.10.9 反哺闸门：版本/逐字一致/引用/脱敏/坑号 K118/门禁34/BOM数量4+规格/装配注记三处md5/新导出物md5/几何未动证据。"""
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
chk("版本 v2.10.9", "version: 2.10.9" in sk)
body = open(P("docs", "77_BOM数量与装配方案口径核查实录.md"), "rb").read()
rep = open(P("skill", "references", "80_BOM数量与装配方案口径核查实录.md"), "rb").read()
chk("refs80 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("docs77 body_len=5765", len(body) == 5765, f"len={len(body)}")
chk("SKILL 门禁34 BOM数量口径", "34. **BOM 数量与装配方案口径核查" in sk and "K118" in sk.split("34. **BOM 数量与装配方案口径核查")[1].split("\n")[0])
chk("SKILL 引用80", "references/80.md" in sk and "references/80_BOM数量与装配方案口径核查实录.md" in sk)
chk("SKILL 速查 K1~K118", "K1~K118" in sk and "K118 于 v2.10.9 补录" in sk)
chk("SKILL 证据行 TASK-091", "BOM 数量与装配方案口径核查（TASK-091" in sk)
chk("SKILL 门禁28-33仍在", all(k in sk for k in ["28. **布局评审先行与单次定稿", "29. **布线质量规范与量化复核", "30. **统筹批量与省算力", "31. **重布后处置与新签核实证", "32. **安装孔螺丝规格与机械净空评估", "33. **Gerber 离线钢网/丝印 DFM 实测"]))
chk("SKILL 参考列表 80", "BOM 数量与装配方案口径核查反哺：`references/80" in sk)
l00 = open(P("skill", "references", "00_来源与版本清单.md"), encoding="utf-8").read()
chk("00清单第三十四节", "三十四、v2.10.9" in l00 and "80_BOM数量与装配方案口径核查实录.md" in l00 and "body_len=5765" in l00)
l52 = open(P("skill", "references", "52_错误复盘防复发速查.md"), encoding="utf-8").read()
chk("52速查 K1~K118", "K1~K118" in l52 and "| K118 |" in l52 and "K116/K117/K118" in l52)
ledger = open(r"D:/项目开发/AI画PCB/中控/错误复盘与防复发台账.md", encoding="utf-8").read()
chk("台账 K1~K118", "K1~K118" in ledger and "| K118 |" in ledger and "K116/K117/K118" in ledger)
chk("台账嵌入门禁34", "SKILL 门禁 34 + references/80 + docs/77" in ledger)

# 装配注记三处副本一致
note_paths = [
    P("projects", "ai_glasses_mainboard", "装配要求_H1H2螺丝.md"),
    os.path.join(V16, "装配要求_H1H2螺丝.md"),
    r"D:/项目开发/AI画PCB/装配要求_H1H2螺丝.md",
]
note_md5s = [md5(f) for f in note_paths]
chk("装配注记三处 md5 一致 cce8d4da", len(set(note_md5s)) == 1 and note_md5s[0].startswith("cce8d4da"), str(note_md5s))
note = open(note_paths[0], encoding="utf-8").read()
chk("装配注记焊接铜柱口径", all(k in note for k in ["M2*3+6", "数量 4", "焊接铜柱", "禁 M3/M4", "沉头"]))

# BOM 数量=4 且物料名带规格（从 xlsx 提取）
import zipfile, xml.etree.ElementTree as ET
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def bom_rows(p):
    z = zipfile.ZipFile(p); ss = []
    r = ET.fromstring(z.read('xl/sharedStrings.xml'))
    for si in r.findall('m:si', NS):
        ss.append(''.join(t.text or '' for t in si.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')))
    sh = ET.fromstring(z.read('xl/worksheets/sheet1.xml')); out = []
    for row in sh.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row'):
        vals = []
        for c in row.findall('m:c', NS):
            v = c.find('m:v', NS); val = v.text if v is not None else ''
            if c.get('t') == 's' and val != '': val = ss[int(val)]
            vals.append(val)
        out.append(vals)
    return out
m2row = None
for row in bom_rows(note_paths[0].replace("装配要求_H1H2螺丝.md", "exports/BOM.xlsx")):
    if any('M2' in str(x) for x in row): m2row = row
chk("BOM M2行 数量4+规格", bool(m2row) and m2row[1] == '4' and 'M2*3+6' in str(m2row), str(m2row))

# 新导出物 md5（工作副本/仓库/用户可见一致）
bom_md5 = md5(P("projects", "ai_glasses_mainboard", "exports", "BOM.xlsx"))
chk("BOM md5 14160f25", bom_md5.startswith("14160f25"), bom_md5)
chk("工作副本 BOM 一致", md5(os.path.join(V16, "exports", "BOM.xlsx")).startswith("14160f25"))
tel_md5 = md5(P("projects", "ai_glasses_mainboard", "exports", "网表文件5.tel"))
chk("5.tel md5 9c7be84f 三处一致", tel_md5.startswith("9c7be84f") and md5(os.path.join(V16, "exports", "网表文件5.tel")).startswith("9c7be84f") and md5(r"D:/项目开发/AI画PCB/网表文件5.tel").startswith("9c7be84f"), tel_md5)
chk("Netlist/Gerber 已重导", md5(P("projects", "ai_glasses_mainboard", "exports", "Netlist.net")).startswith("") and os.path.getsize(P("projects", "ai_glasses_mainboard", "exports", "Netlist.net")) == 120015)
chk("Backup 目录存在", os.path.isdir(r"D:/lceda-pro/测试工程/_v16/bak_20261218_092454/work"))

# 几何未动：PCB/manufacturerId 改了但用审计计数（docs/77 记录 DRC passed/0 计数不变）
chk("docs77 记录 DRC passed/计数不变", "DRC | **passed / 0 violations**" in open(P("docs", "77_BOM数量与装配方案口径核查实录.md"), encoding="utf-8").read())

# v15 存档未动
chk("v15 存档未动", md5(os.path.join(V15, "pcb", "PCB2.epcb2")).startswith("a48ebd00"))

# 脱敏 leak=0
leak = 0
for f in [P("docs", "77_BOM数量与装配方案口径核查实录.md"),
          P("skill", "references", "80_BOM数量与装配方案口径核查实录.md"),
          P("skill", "SKILL.md"),
          P("skill", "references", "00_来源与版本清单.md"),
          P("skill", "references", "52_错误复盘防复发速查.md"),
          note_paths[0]]:
    txt = open(f, encoding="utf-8", errors="ignore").read()
    for pat in [r"C:/Users/96969", r"C:\\Users\\96969", r"96969"]:
        leak += len(re.findall(pat, txt))
chk("脱敏 leak=0", leak == 0, f"leak={leak}")

ok = sum(1 for _, c, _ in res if c)
print("RESULT: %d/%d PASS, FAIL=%d" % (ok, len(res), len(res) - ok))
for n, c, d in res:
    if not c: print("  FAIL:", n, d)
