#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prefab_audit.py —— 打样前终审辅助脚本（只读，不改工程/导出物）

对应 skill 门禁 35（F1~F5），见 references/81 / docs/78。
用法：
    python prefab_audit.py <project_dir> [--tel <path_to_tel>]

<project_dir> 为含 pcb/、sch/、exports/ 的 EDA 工程目录（仓库 projects/<板> 或工作副本）。
做 5 件事：
  F1 文件存在 + 逐文件 md5 记录；
  F2 最新 Protel .tel 与 exports/Netlist.net 逐网逐脚逐位号比对（缺 .tel 则 FAIL 并提示现场导出）；
  F3 BOM.xlsx（Quantity/Designator/Supplier Part）与 Netlist 位号/器件数交叉核对；
  F4 工程文件记录（计数/DRC 以新会话实测为准，本脚本只列文件 md5 与大小）；
  F5 Gerber.zip 条目齐全性 + GKO 板框尺寸 + 钻孔统计。
退出码：0 全 PASS；1 有 FAIL；2 缺网表（需现场导出后复核）。
口径：只读，不登录/下单/付款；数值全部来自磁盘实测，不猜。
"""
import sys, os, re, json, hashlib, zipfile, glob
import xml.etree.ElementTree as ET

NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
CHECKS = []


def chk(name, ok, detail=''):
    CHECKS.append((name, bool(ok), str(detail)))
    return bool(ok)


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def bom_rows(path):
    z = zipfile.ZipFile(path)
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        root = ET.fromstring(z.read('xl/sharedStrings.xml'))
        for si in root.findall('m:si', NS):
            ss.append(''.join(t.text or '' for t in si.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t')))
    sh = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    grid = []
    for row in sh.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row'):
        vals = {}
        for c in row.findall('m:c', NS):
            ref = c.get('r')
            col = ''.join(ch for ch in ref if ch.isalpha())
            v = c.find('m:v', NS)
            val = v.text if v is not None else ''
            if c.get('t') == 's' and val != '':
                val = ss[int(val)]
            isv = c.find('m:is', NS)
            if isv is not None:
                val = ''.join(t.text or '' for t in isv.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t'))
            vals[col] = val
        grid.append(vals)
    header = grid[0] if grid else {}
    name2col = {v.strip(): k for k, v in header.items() if v}
    out = []
    for row in grid[1:]:
        if not row:
            continue
        rec = {name: (row.get(col) or '').strip() for name, col in name2col.items()}
        if not rec.get('Designator'):
            continue
        out.append(rec)
    return out


def parse_netlist(path):
    net = json.load(open(path, encoding='utf-8'))
    comps = net.get('components', {})
    des = []
    nets = {}
    total_pins = 0
    bom_yes = 0
    no_supplier = []
    for uid, c in comps.items():
        p = c.get('props', {})
        d = (p.get('Designator') or '').strip()
        if d:
            des.append(d)
        if str(p.get('Add into BOM', '')).strip().lower() == 'yes':
            bom_yes += 1
        if not (p.get('Supplier Part') or '').strip():
            no_supplier.append(d)
        for num, pi in (c.get('pinInfoMap') or {}).items():
            total_pins += 1
            n = (pi.get('net') or '').strip()
            if n:
                nets.setdefault(n, set()).add((d, str(num)))
    return des, nets, total_pins, bom_yes, no_supplier


def parse_tel(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    des = re.findall(r'DESIGNATOR\n([^\n]+)', txt)
    idx = txt.rfind('*\n]')
    tail = txt[idx + 3:] if idx >= 0 else ''
    blocks = re.findall(r'\(\n([^\n]+) \n(.*?)\n\)', tail, re.S)
    nets = {}
    for name, body in blocks:
        pins = set()
        for line in body.strip().split('\n'):
            if not line.strip():
                continue
            tok = line.split()[0]
            if '-' in tok:
                dsg, pin = tok.rsplit('-', 1)
                pins.add((dsg, pin))
        nets[name.strip()] = pins
    return set(d.strip() for d in des), nets


def gerber_info(path):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    info = {'entries': names}
    required = ['Gerber_TopLayer.GTL', 'Gerber_BottomLayer.GBL', 'Gerber_TopSilkscreenLayer.GTO',
                'Gerber_BottomSilkscreenLayer.GBO', 'Gerber_TopSolderMaskLayer.GTS', 'Gerber_BottomSolderMaskLayer.GBS',
                'Gerber_TopPasteMaskLayer.GTP', 'Gerber_BoardOutlineLayer.GKO', 'Drill_PTH_Through.DRL']
    info['missing'] = [r for r in required if r not in names]
    if 'Gerber_BoardOutlineLayer.GKO' in names:
        gko = z.read('Gerber_BoardOutlineLayer.GKO').decode('utf-8', 'replace')
        m = re.search(r'%FSLA[X]\d(\d)[Y]\d\d\*%', gko)
        dec = int(m.group(1)) if m else 5
        unit_mm = not ('%MOIN*%' in gko or 'MOIN' in gko)
        xs = [int(v) for v in re.findall(r'X(-?\d+)', gko)]
        ys = [int(v) for v in re.findall(r'Y(-?\d+)', gko)]
        if xs and ys:
            f = 10 ** dec
            f = f / 39.3701 if unit_mm else f  # raw/10^dec=mm -> mil
            info['gko_w_mil'] = round((max(xs) - min(xs)) / f, 1)
            info['gko_h_mil'] = round((max(ys) - min(ys)) / f, 1)
            info['gko_w_mm'] = round(info['gko_w_mil'] * 0.0254, 2)
            info['gko_h_mm'] = round(info['gko_h_mil'] * 0.0254, 2)
    drills = {}
    for n in names:
        if n.lower().endswith('.drl'):
            t = z.read(n).decode('utf-8', 'replace')
            tools = dict((tid, float(d)) for tid, d in re.findall(r'^T(\d+)C([\d.]+)', t, re.M))
            cur = None
            holes = []
            for line in t.split('\n'):
                mt = re.match(r'^T(\d+)$', line.strip())
                if mt:
                    cur = mt.group(1)
                elif re.match(r'^X-?[\d.]+Y-?[\d.]+', line.strip()) and cur:
                    holes.append(cur)
            from collections import Counter
            cnt = Counter(holes)
            drills[n] = {'tools': tools, 'total': len(holes),
                         'by_tool': {k: {'dia_mm': tools.get(k), 'count': v} for k, v in sorted(cnt.items(), key=lambda x: int(x[0]))}}
    info['drills'] = drills
    return info


def main():
    args = [a for a in sys.argv[1:]]
    tel_arg = None
    if '--tel' in args:
        i = args.index('--tel')
        tel_arg = args[i + 1]
        args = args[:i] + args[i + 2:]
    if not args:
        print(__doc__)
        return 1
    proj = os.path.abspath(args[0])
    exports = os.path.join(proj, 'exports')
    print('== 打样前终审辅助（只读）project =', proj)
    files = {
        'BOM': os.path.join(exports, 'BOM.xlsx'),
        'Netlist': os.path.join(exports, 'Netlist.net'),
        'Gerber': os.path.join(exports, 'Gerber.zip'),
    }
    pcbs = sorted(glob.glob(os.path.join(proj, 'pcb', '*.epcb2')))
    schs = sorted(glob.glob(os.path.join(proj, 'sch', '*', '*.esch2')) + glob.glob(os.path.join(proj, 'sch', '*.esch2')))
    for k, p in files.items():
        ok = os.path.isfile(p)
        chk('F1 存在 %s' % k, ok, p if ok else '缺失 ' + p)
        if ok:
            print('  %-8s %s  md5=%s  %d B' % (k, os.path.relpath(p, proj), md5(p), os.path.getsize(p)))
    for p in pcbs + schs:
        print('  工程文件  %s  md5=%s  %d B' % (os.path.relpath(p, proj), md5(p), os.path.getsize(p)))
    chk('F1 存在 PCB 工程文件', bool(pcbs), ','.join(pcbs[:2]))
    chk('F1 存在原理图文件', bool(schs), ','.join(schs[:2]))

    # ---------- F2 网表 ----------
    if tel_arg:
        tels = [tel_arg]
    else:
        tels = sorted(glob.glob(os.path.join(exports, '*.tel')))
        if not tels:
            tels = sorted(glob.glob(os.path.join(proj, '..', '..', '*.tel')))
    tel_ok = False
    if not tels:
        chk('F2 找到 Protel 网表(.tel)', False,
            '未找到 .tel → 需现场导出（scripts/export_fab.js 重导 Netlist.net，并在 EDA 导出 Protel 2.0 .tel）后复核')
        return finish(2)
    print('== tel 候选:', [os.path.basename(t) for t in tels])
    for t in tels:
        print('  %s  md5=%s  %d B' % (os.path.basename(t), md5(t), os.path.getsize(t)))

    nl_ok = os.path.isfile(files['Netlist']) and os.path.isfile(files['BOM']) and os.path.isfile(files['Gerber'])
    if not nl_ok:
        print('  !! 缺少 BOM/Netlist/Gerber，停止交叉比对')
        return finish(1)
    net_des, net_nets, total_pins, bom_yes, no_supplier = parse_netlist(files['Netlist'])
    print('== Netlist.net: 器件 %d / 网 %d / 引脚 %d（相连 %d）/ Add into BOM=yes %d' % (
        len(net_des), len(net_nets), total_pins, sum(len(v) for v in net_nets.values()), bom_yes))

    # 多个 tel 时：候选里「与 Netlist 逐网逐脚一致」者中取最新（mtime 最大，其次文件名序号最大）；
    # 无一一致则取最新者并列出差异。避免把旧 3/4.tel 当最新（它们网表连接相同、只差规格文字）。
    def _tel_rank(t):
        m = re.search(r'(\d+)', os.path.basename(t))
        return (os.path.getmtime(t), int(m.group(1)) if m else 0)
    tels_sorted = sorted(tels, key=_tel_rank)
    parsed = {}
    match_list = []
    for t in tels_sorted:
        td, tn = parse_tel(t)
        parsed[t] = (td, tn)
        t_ok = (set(td) == set(net_des)) and (set(tn) == set(net_nets)) and all(tn.get(n, set()) == net_nets.get(n, set()) for n in net_nets)
        print('  [%s] 器件 %d / 网 %d / 引脚 %d  与Netlist逐网逐脚=%s' % (
            os.path.basename(t), len(td), len(tn), sum(len(v) for v in tn.values()), '一致' if t_ok else '不一致'))
        if t_ok:
            match_list.append(t)
    chosen = match_list[-1] if match_list else tels_sorted[-1]
    if chosen != tels_sorted[-1]:
        print('  WARN: 最新 tel（%s）与 Netlist 不一致，已改用一致者 %s' % (os.path.basename(tels_sorted[-1]), os.path.basename(chosen)))
    # 最新 tel 与上一版不同内容时列差异行数
    if len(tels_sorted) > 1:
        prev = tels_sorted[-2]
        if md5(prev) != md5(chosen):
            import difflib
            d = list(difflib.unified_diff(open(prev, encoding='utf-8', errors='replace').read().splitlines(),
                                          open(chosen, encoding='utf-8', errors='replace').read().splitlines(), lineterm='', n=0))
            changed = sum(1 for l in d if (l.startswith('-') or l.startswith('+')) and not l.startswith('---') and not l.startswith('+++'))
            print('  diff %s → %s: 变更行 %d（须人工确认仅预期字段/顺序、电气零变化；网表连接以本脚本逐网逐脚结果为准）' % (os.path.basename(prev), os.path.basename(chosen), changed))
    if not match_list:
        # 详细列出差异（用最新 tel）
        t = chosen
        td, tn = parsed[t]
        alln = set(tn) | set(net_nets)
        diffs = []
        for n in sorted(alln):
            a, b = net_nets.get(n, set()), tn.get(n, set())
            if a != b:
                diffs.append('%s: netlist-only=%s tel-only=%s' % (n, sorted(a - b)[:5], sorted(b - a)[:5]))
        chk('F2 .tel 与 Netlist.net 逐网逐脚一致', False, '; '.join(diffs[:6]) or ('位号差异 ' + str(sorted(set(td) ^ set(net_des)))))
    else:
        chk('F2 .tel 与 Netlist.net 逐网逐脚一致', True, os.path.basename(chosen))

    # tel 版本差分提示（新旧并存）
    if len(tels) > 1:
        md5s = {os.path.basename(t): md5(t) for t in tels}
        same = len(set(md5s.values())) < len(md5s)
        print('  tel md5:', md5s, '有重复内容' if same else '')
        if chosen:
            print('  → 下单/比对只用最新【%s】，其余旧版标「勿用」' % os.path.basename(chosen))

    # ---------- F3 BOM ----------
    rows = bom_rows(files['BOM'])
    bom_des = []
    qty_sum = 0
    bad_qty = []
    for r in rows:
        q = int(float(r.get('Quantity') or 0))
        ds = [x.strip() for x in (r.get('Designator') or '').split(',') if x.strip()]
        qty_sum += q
        if len(ds) != q:
            bad_qty.append('%s qty=%s des=%d' % (r.get('Designator'), q, len(ds)))
        bom_des += ds
    dup = sorted(set(d for d in bom_des if bom_des.count(d) > 1))
    print('== BOM: 行 %d / 数量合计 %d / 位号 %d（唯一 %d）/ 唯一料号 %d' % (
        len(rows), qty_sum, len(bom_des), len(set(bom_des)), len(set(r.get('Supplier Part', '') for r in rows if r.get('Supplier Part')))))
    chk('F3 BOM 每行 Quantity = 位号数', not bad_qty, '; '.join(bad_qty))
    chk('F3 BOM 数量合计 = 器件数', qty_sum == len(net_des), 'BOM=%d Netlist=%d' % (qty_sum, len(net_des)))
    chk('F3 BOM 位号集合 = Netlist 位号', set(bom_des) == set(net_des), '差异=' + str(sorted(set(bom_des) ^ set(net_des))))
    chk('F3 BOM 位号无重复', not dup, str(dup))
    chk('F3 BOM 每行有立创料号', all((r.get('Supplier Part') or '').strip() for r in rows),
        '缺=' + str([r.get('Designator') for r in rows if not (r.get('Supplier Part') or '').strip()]))
    chk('F3 Netlist 器件全在 BOM 且 Add into BOM=yes', bom_yes == len(net_des) and not no_supplier,
        'bom_yes=%d/%d 无料号=%s' % (bom_yes, len(net_des), no_supplier))

    # ---------- F5 Gerber ----------
    gi = gerber_info(files['Gerber'])
    print('== Gerber: 条目 %d；缺失 %s' % (len(gi['entries']), gi['missing'] or '无'))
    if 'gko_w_mm' in gi:
        print('   GKO 板框: %.1f x %.1f mil = %.2f x %.2f mm' % (gi['gko_w_mil'], gi['gko_h_mil'], gi['gko_w_mm'], gi['gko_h_mm']))
    for n, d in gi['drills'].items():
        big = {k: v for k, v in d['by_tool'].items() if v['dia_mm'] and v['dia_mm'] >= 2.4}
        print('   钻孔 %-28s 总孔 %d  大孔(>=2.4mm): %s' % (n, d['total'], big if big else '无'))
    chk('F5 Gerber 关键层齐全', not gi['missing'], '缺=' + str(gi['missing']))
    chk('F5 GKO 板框可读', 'gko_w_mm' in gi, '%.2f x %.2f mm (%.0f x %.0f mil)' % (
        gi.get('gko_w_mm', 0), gi.get('gko_h_mm', 0), gi.get('gko_w_mil', 0), gi.get('gko_h_mil', 0)))

    # 追加提醒项（不判 FAIL）
    print('== 提醒：F4 新会话 DRC/计数、F6 装配注记/DFM 同版、F7 判定汇报、F8 红线、F9 下单选择提示（AskUserQuestion）须人工/AI 逐项过，脚本不替代。')
    return finish(0 if all(c for _, c, _ in CHECKS) else 1)


def finish(code):
    ok = sum(1 for _, c, _ in CHECKS if c)
    print('\nRESULT: %d/%d PASS, FAIL=%d' % (ok, len(CHECKS), len(CHECKS) - ok))
    for n, c, d in CHECKS:
        if not c:
            print('  FAIL:', n, '|', d)
    print('EXIT', code)
    return code


if __name__ == '__main__':
    sys.exit(main())
