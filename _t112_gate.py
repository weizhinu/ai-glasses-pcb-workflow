# -*- coding: utf-8 -*-
"""TASK-112 / v2.10.20 反哺闸门（K131）：版本/逐字一致/引用/脱敏/门禁45/工程md5不变/付费副本同步。"""
import os, re, hashlib

R = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(R)
PAID = os.path.join(os.path.dirname(ROOT), "WB付费产品素材", "AI画PCB_嘉立创EDA电路生成工作流")
P = lambda *a: os.path.join(R, *a)
res = []

def chk(n, c, d=""):
    res.append((n, bool(c), str(d)))

def md5(f):
    return hashlib.md5(open(f, "rb").read()).hexdigest()

def rd(f):
    return open(f, encoding="utf-8").read()

sk = rd(P("skill", "SKILL.md"))
chk("版本 v2.10.20", "version: 2.10.20" in sk)
chk("SKILL 参考份数 44=40 docs+4 prompts", "44 份：40 docs + 4 prompts" in sk)
chk("速查范围 K1~K131+S1", "K1~K131+S1" in sk)
chk("K131 补录版本", "K131 于 v2.10.20 补录" in sk)
chk("速查含 K131 动作", "DFM 以当前版 Gerber 现场解析勿继承旧 audit" in sk)
chk("阶段⑧含门禁45指针", "门禁 45" in sk and "references/91" in sk)
chk("分工表含门禁45", "DFM 重跑/索引刷新/测试脚本修复必过门禁 45" in sk)
chk("反哺列表含 TASK-111", "残留一次清理方法级经验（TASK-111，不改板）" in sk)

body = open(P("docs", "89_残留一次清理方法级经验实录.md"), "rb").read()
rep = open(P("skill", "references", "91_残留一次清理方法级经验实录.md"), "rb").read()
chk("refs91 逐字一致", rep.endswith(body) and len(rep) > len(body), f"body={len(body)} rep={len(rep)}")
chk("refs91 锚点源路径", "docs/89_残留一次清理方法级经验实录.md" in rep.decode("utf-8")[:500])

parts = sk.split("45. **残留一次清理与旧版报告留痕")
chk("SKILL 门禁45 存在", len(parts) == 2)
if len(parts) == 2:
    line45 = parts[1].split("\n")[0]
    for key in ["K131", "当前版 Gerber 现场解析", "勿继承旧 audit", "git rev-parse --show-toplevel",
                "[待核实]", "exit 0", "只加「勿用", "不物理删除", "提交材料索引", "md5 不变",
                "不改板", "不改工程与导出物四件", "不下单/付款/签字", "不碰用户 GUI 会话", "references/91.md"]:
        chk("门禁45 含 " + key, key in line45)

t52 = rd(P("skill", "references", "52_错误复盘防复发速查.md"))
chk("52 台账含 K131", "| K131 |" in t52 and "门禁 45（K131）" in t52)
t00 = rd(P("skill", "references", "00_来源与版本清单.md"))
chk("00 清单第四十五节", "## 四十五、v2.10.20" in t00 and "91_残留一次清理方法级经验实录.md" in t00)
ag = rd(os.path.join(ROOT, "中控", "AGENTS.md"))
chk("中控AGENTS §28", "## 28. 残留一次清理与旧版报告留痕" in ag and "门禁 45" in ag)

# 付费副本同步 4 文件 diff 0
for rel in ["skill/SKILL.md", "skill/references/00_来源与版本清单.md",
            "skill/references/52_错误复盘防复发速查.md", "skill/references/91_残留一次清理方法级经验实录.md"]:
    a, b = P(*rel.split("/")), os.path.join(PAID, *rel.split("/"))
    chk("付费副本同步 " + rel, os.path.exists(b) and md5(a) == md5(b))

# 脱敏零命中
leak_words = ["96969", "C:\\Users\\96969"]
for rel in ["docs/89_残留一次清理方法级经验实录.md", "skill/references/91_残留一次清理方法级经验实录.md",
            "skill/SKILL.md", "skill/references/52_错误复盘防复发速查.md", "skill/references/00_来源与版本清单.md"]:
    txt = rd(P(*rel.split("/")))
    chk("脱敏零命中 " + rel, not any(w in txt for w in leak_words))

# TASK-111 闸门与四项交付仍在盘
chk("_t111_gate.py 在盘", os.path.getsize(P("_t111_gate.py")) > 1000)
chk("docs/15 索引刷新到 102 条", "102" in rd(P("docs", "15_提交材料索引清单.md")))
chk("DFM V18 报告在盘", os.path.getsize(os.path.join(ROOT, "DFM实测报告_钢网与丝印_v18.md")) > 3000)

# 不改工程与导出物：git diff 名单只含 TASK-111 四处 + K131 反哺三处文书
import subprocess
out = subprocess.run(["git", "-c", "core.quotePath=false", "diff", "--name-only"],
                     cwd=R, capture_output=True, text=True, encoding="utf-8").stdout
changed = sorted(x.strip() for x in out.splitlines() if x.strip())
allowed = sorted([
    "docs/15_提交材料索引清单.md",
    "docs/87_V18工程来源实录.md",
    "skill/scripts/test_01_project_created.sh",
    "tests/test_01_project_created.sh",
    "skill/SKILL.md",
    "skill/references/00_来源与版本清单.md",
    "skill/references/52_错误复盘防复发速查.md",
])
chk("工作区仅 TASK-111 四处 + K131 反哺三处文书、工程零改动（或已提交干净）",
    changed in ([], allowed), f"changed={changed}")

bad = [n for n, c, d in res if not c]
print(f"TOTAL={len(res)} PASS={len(res)-len(bad)} FAIL={len(bad)}")
for n, c, d in res:
    if not c:
        print("FAIL", n, d)
print("GATE", "PASS" if not bad else "FAIL")
raise SystemExit(0 if not bad else 1)
