# -*- coding: utf-8 -*-
"""TASK-111 (轮53) 残留一次清理 · 自检闸门
只读校验：不改文件、不联网、不碰 GUI。
四项：①V18 DFM 离线重跑 ②docs/87 行数订正 ③test_01 路径修复 ④docs/15 同步。
红线：不改板/不改工程导出物四件 md5/旧件不物理删除/不虚勾。
"""
import io, os, re, sys, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(ROOT)  # D:/项目开发/AI画PCB

def rd(p):
    return io.open(p, encoding='utf-8').read()

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

bad = []
cnt = {'t': 0}
def chk(name, cond, detail=''):
    cnt['t'] += 1
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond:
        bad.append(name)

# ---------- ① V18 DFM ----------
rep18 = rd(os.path.join(WS, 'DFM实测报告_钢网与丝印_v18.md'))
data18_path = os.path.join(WS, 'DFM实测数据_v18.json')
data18 = rd(data18_path)
chk('①V18 DFM 报告在盘', os.path.getsize(os.path.join(WS, 'DFM实测报告_钢网与丝印_v18.md')) > 3000)
chk('①V18 DFM 数据 json 在盘', os.path.getsize(data18_path) > 1500)
for kw in ['1175bdb09016026fa0eb835f597cafda', '116', '74', '46', '漏印 0', '13.8mil', '14 处', '3.94mil', 'TASK-111']:
    chk('①报告含 ' + kw, kw in rep18)
for kw in ['1175bdb09016026fa0eb835f597cafda', '"smd_pads": 116', '"flash": 74', '"region": 46', '"press_count": 14', '"min_gap_mil": 13.8', '"task": "TASK-111"']:
    chk('①数据 json 含 ' + kw, kw in data18)
chk('①旧 v17 报告加勿用横幅', '勿用 · v17 旧版' in rd(os.path.join(WS, 'DFM实测报告_钢网与丝印_v17.md')))
chk('①旧 v16 报告勿用横幅仍在', '勿用 · v16 旧版' in rd(os.path.join(WS, 'DFM实测报告_钢网与丝印.md')))
chk('①旧 v17 报告未物理删除', os.path.exists(os.path.join(WS, 'DFM实测报告_钢网与丝印_v17.md')))
chk('①旧 v17 数据未物理删除', os.path.exists(os.path.join(WS, 'DFM实测数据_v17.json')))
chk('①新报告指向现行 v18 而非 v17 作有效版', '当前有效版本见同目录 `DFM实测报告_钢网与丝印_v18.md`' in rd(os.path.join(WS, 'DFM实测报告_钢网与丝印_v17.md')))
chk('①实测脚本在盘', os.path.exists('D:/lceda-pro/测试工程/_v18/dfm_v18/dfm_v18.py'))
chk('①解析脚本在盘', os.path.exists('D:/lceda-pro/测试工程/_v18/dfm_v18/parse_gerber.py'))
chk('①几何原始数据 239pads/52comps 在盘', os.path.exists('D:/lceda-pro/测试工程/_v18/dfm_v18/v18_geom_raw.json'))

# ---------- ② docs/87 行数 ----------
d87 = rd(os.path.join(ROOT, 'docs/87_V18工程来源实录.md'))
chk('②docs/87 订正为 36 数据行', 'BOM 统计：36 数据行' in d87)
chk('②docs/87 记录订正理由', '原写 35 数据行为笔误' in d87)
chk('②docs/87 数量合计/位号仍 52', '数量合计 52 / 位号 52 唯一' in d87)
chk('②docs/87 不再有孤立 35 数据行断言', 'BOM 统计：35 数据行' not in d87)

# ---------- ③ test_01 路径修复 ----------
t1a = rd(os.path.join(ROOT, 'skill/scripts/test_01_project_created.sh'))
t1b = rd(os.path.join(ROOT, 'tests/test_01_project_created.sh'))
chk('③test_01 两处同步（md5 相同）', md5(os.path.join(ROOT, 'skill/scripts/test_01_project_created.sh')) == md5(os.path.join(ROOT, 'tests/test_01_project_created.sh')))
for label, t in [('skill/scripts', t1a), ('tests', t1b)]:
    chk('③' + label + ' 指向真 .eprj3 文件', 'ESP32最小系统demo_.eprj3' in t)
    chk('③' + label + ' 用脚本位置推导仓库根', 'git -C "$HERE" rev-parse --show-toplevel' in t)
    chk('③' + label + ' 自动判定 PASS', '[PASS] doctor connected=true' in t and 'exit 1' in t)
    chk('③' + label + ' 不再有旧目录硬编码断言', 'PROJECT="projects/esp32s3_min_system/esp32s3_min_system.eprj3"' not in t)
chk('③test_01 实跑证据在盘', os.path.exists('D:/lceda-pro/测试工程/_v18/t111_test01.out'))
chk('③test_01 实跑输出含 [PASS]', '[PASS]' in rd('D:/lceda-pro/测试工程/_v18/t111_test01.out'))

# ---------- ④ docs/15 同步 ----------
d15 = rd(os.path.join(ROOT, 'docs/15_提交材料索引清单.md'))
for kw in ['91ea552', '102 条', 'V18 插拔版', '52 器件/239 焊盘/1111 线/166 孔', '四件在盘', 'test_01 路径已修', '本人录', 'docs/11 的分工与交叉引用']:
    chk('④docs/15 含 ' + kw, kw in d15)
chk('④docs/15 保留与 docs/11 分工节', '## 三、与 docs/11 的分工与交叉引用' in d15)
chk('④docs/15 不再有 exports 空快照', 'exports/`（当前空）' not in d15 and '制造文件导出目录（当前空）' not in d15)
chk('④docs/15 不再有 待12/28 生成真工程', '真工程待12/28生成' not in d15)
chk('④docs/15 答问备稿不再待 TASK-030', '⏳待TASK-030' not in d15)

# ---------- 红线：工程与导出物 md5 不变 ----------
EXP = os.path.join(ROOT, 'projects/ai_glasses_mainboard/exports')
expect = {
    'AIGlasses_v2.eprj3': '8b1cf31c',
    'pcb/PCB2.epcb2': '138a93c0',
    'exports/BOM.xlsx': '923a72eb',
    'exports/Netlist.net': '8740b657',
    'exports/Gerber.zip': '1175bdb0',
    'exports/网表文件5.tel': 'f3f3cbb9',
}
base = os.path.join(ROOT, 'projects/ai_glasses_mainboard')
for rel, pre in expect.items():
    p = os.path.join(base, rel)
    chk('红线 md5 不变 ' + rel, md5(p).startswith(pre), md5(p)[:8])

# ---------- 脱敏 ----------
LEAK = re.compile(r'研发部|采购部|赛事部|weizhinu|疑似账户|得物')
# 公开仓库路径 weizhinu/ai-glasses-pcb-workflow 是 README/提交材料已公开信息（非私有账户），白名单排除
PUB = 'weizhinu/ai-glasses-pcb-workflow'
for label, txt in [('rep18', rep18), ('data18', data18), ('d15', d15), ('d87', d87), ('t1a', t1a)]:
    chk('脱敏 ' + label, not LEAK.search(txt.replace(PUB, '')))

print('TOTAL %d/%d PASS leak=0' % (cnt['t'] - len(bad), cnt['t']))
raise SystemExit(0 if not bad else 1)
