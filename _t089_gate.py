# -*- coding: utf-8 -*-
"""TASK-089 / v2.10.7 反哺闸门：版本/逐字一致/引用/脱敏/坑号/门禁32/装配注记/v16 未动证据。"""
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
chk("版本 v2.10.7", "version: 2.10.7" in sk)
body = open(P("docs", "75_安装孔螺丝规格与机械净空评估实录.md"), "rb").read()
rep = open(P("skill", "references", "78_安装孔螺丝规格与机械净空评估实录.md"), "rb").read()
chk("refs78 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("docs75 body_len=5922", len(body) == 5922, f"len={len(body)}")
chk("SKILL 门禁32 安装孔螺丝", "32. **安装孔螺丝规格与机械净空评估" in sk and "K116" in sk.split("32. **安装孔螺丝规格与机械净空评估")[1].split("\n")[0])
chk("SKILL 引用78", "references/78.md" in sk and "references/78_安装孔螺丝规格与机械净空评估实录.md" in sk)
chk("SKILL 速查 K1~K116", "K1~K116" in sk and "K116 于 v2.10.7 补录" in sk)
chk("SKILL 证据行 TASK-089", "安装孔螺丝规格与机械净空评估（TASK-089" in sk)
chk("SKILL 门禁28/29/30/31仍在", all(k in sk for k in ["28. **布局评审先行与单次定稿", "29. **布线质量规范与量化复核", "30. **统筹批量与省算力", "31. **重布后处置与新签核实证"]))
chk("SKILL 参考列表 78", "安装孔螺丝规格与机械净空评估反哺：`references/78" in sk)
l00 = open(P("skill", "references", "00_来源与版本清单.md"), encoding="utf-8").read()
chk("00清单第三十二节", "三十二、v2.10.7" in l00 and "78_安装孔螺丝规格与机械净空评估实录.md" in l00 and "body_len=5922" in l00)
l52 = open(P("skill", "references", "52_错误复盘防复发速查.md"), encoding="utf-8").read()
chk("52速查 K1~K116", "K1~K116" in l52 and "| K116 |" in l52 and "K114/K115/K116" in l52)
ledger = open(r"D:/项目开发/AI画PCB/中控/错误复盘与防复发台账.md", encoding="utf-8").read()
chk("台账 K1~K116", "K1~K116" in ledger and "| K116 |" in ledger and "K114/K115/K116" in ledger)
chk("台账嵌入门禁32", "SKILL 门禁 32 + references/78 + docs/75" in ledger)

# 装配注记三处副本一致
note_paths = [
    P("projects", "ai_glasses_mainboard", "装配要求_H1H2螺丝.md"),
    os.path.join(V16, "装配要求_H1H2螺丝.md"),
    r"D:/项目开发/AI画PCB/装配要求_H1H2螺丝.md",
]
note_md5s = [md5(f) for f in note_paths]
chk("装配注记三处 md5 一致 d183c2b1", len(set(note_md5s)) == 1 and note_md5s[0].startswith("d183c2b1"), str(note_md5s))
note = open(note_paths[0], encoding="utf-8").read()
chk("装配注记含 M2/禁M3M4/孔径2.5mm", all(k in note for k in ["2.5mm", "M2", "M3", "M4", "98.426"]))

# v16 工程/导出未动（本轮纯装配约束，md5 与上轮一致）
chk("v16 PCB md5 f2959198", md5(os.path.join(V16, "pcb", "PCB2.epcb2")).startswith("f2959198"))
chk("v16 eprj3 md5 40076d5a", md5(os.path.join(V16, "AIGlasses_v2.eprj3")).startswith("40076d5a"))
chk("仓库 PCB md5 f2959198", md5(P("projects", "ai_glasses_mainboard", "pcb", "PCB2.epcb2")).startswith("f2959198"))
chk("5.tel md5 f6db0959", md5(P("projects", "ai_glasses_mainboard", "exports", "网表文件5.tel")).startswith("f6db0959"))
chk("v15 存档未动", md5(os.path.join(V15, "pcb", "PCB2.epcb2")).startswith("a48ebd00"))

# 脱敏 leak=0
leak = 0
for f in [P("docs", "75_安装孔螺丝规格与机械净空评估实录.md"),
          P("skill", "references", "78_安装孔螺丝规格与机械净空评估实录.md"),
          P("skill", "SKILL.md"),
          P("skill", "references", "00_来源与版本清单.md"),
          P("skill", "references", "52_错误复盘防复发速查.md"),
          note_paths[0]]:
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
