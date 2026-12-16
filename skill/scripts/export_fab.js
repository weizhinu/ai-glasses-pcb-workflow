/**
 * tests/export_fab.js —— 制造文件导出（供 test_03_fab_outputs_exist.sh 经 `invoke --code-file` 调用）
 *
 * 出处（2026-12-14 现场 `lceda-pro doc api` 实证，非编造）：
 *   - DMT_Pcb.getAllPcbsInfo() / DMT_EditorControl.openDocument(uuid) / waitForDocumentReady(tabId, ms)
 *       → 导出针对已打开且就绪的 PCB 文档 [doc api DMT_Pcb / DMT_EditorControl]
 *   - PCB_ManufactureData.getBomFile(fileName, fileType) → File | undefined
 *       [doc api getBomFile；fileType='xlsx'|'csv'，csv 实为 UTF-16LE+TSV]
 *   - PCB_ManufactureData.getNetlistFile(fileName, netlistType) → File | undefined
 *       [doc api getNetlistFile；netlistType 枚举含 'JLCEDA'(=ESYS_NetlistType.JLCEDA_PRO)]
 *   - PCB_ManufactureData.getGerberFile(fileName, ...) → File | undefined
 *       [doc api getGerberFile；默认参数对齐编辑器一键导出]
 *   - SYS_FileSystem.saveFileToFileSystem(uri, fileData) → boolean
 *       [doc api saveFileToFileSystem；uri 用正斜杠完整文件路径，CLI open 会话不受路径白名单限制，父目录须已存在]
 *
 * 入参：__CLI__.args = { outDir: "C:/absolute/path/exports/" }（正斜杠、以 / 结尾、目录须预先存在）
 * 边界：只读导出，不生成/修改电路；未成功项返回 saved:false 与 err，不硬编码 PASS。
 * 注：导出文件存在 != 可打样，打样前仍按 docs/04 人工核对清单逐项过。
 */
const a = __CLI__.args || {};
const outDir = a.outDir || '';
const result = { outDir, exports: [], ok: false, note: '' };

if (!outDir || outDir.slice(-1) !== '/') {
  result.note = '需传 __CLI__.args={outDir:"C:/abs/path/"}（正斜杠且以 / 结尾）';
  return result;
}

// 导出前先等工程树就绪（K27 防复发：waitForReady 单次常 false，必须重试；
// run_workflow.js 实测首轮 false、第2轮才 true），再确保 PCB 文档已打开且激活就绪
try {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  let prjReady = false;
  for (let i = 0; i < 6 && !prjReady; i++) {
    prjReady = await eda.dmt_Project.waitForReady(undefined, 15000);
    if (!prjReady) await sleep(1500); // K28 防复发：重试间必须让出时间，否则6次瞬间跑完仍 false
  }
  result.projectReady = prjReady;
  if (!prjReady) result.note = '工程树 waitForReady 6 次仍 false，PCB 列表可能不完整';
} catch (e) {
  result.note = 'waitForReady 异常 ' + String(e);
}
try {
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  if (!pcbs || !pcbs.length) { result.note = '工程内无 PCB，无法导出制造文件'; return result; }
  const tabId = await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
  const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
  if (!ready) { result.note = 'PCB ' + pcbs[0].name + ' 未就绪'; return result; }
  // K12 防复发：导出前激活目标 PCB，避免多板工程取空板导出空文件
  await eda.dmt_EditorControl.activateDocument(tabId);
  result.pcb = pcbs[0].name;
} catch (e) {
  result.note = '打开 PCB 失败 ' + String(e);
  return result;
}

async function exportOne(label, fileName, makeFile) {
  const rec = { label, fileName, got: false, saved: false, err: '' };
  try {
    const f = await makeFile();
    if (f) {
      rec.got = true;
      rec.name = f.name;
      rec.size = f.size;
      rec.saved = await eda.sys_FileSystem.saveFileToFileSystem(outDir + fileName, f);
      if (!rec.saved) rec.err = 'saveFileToFileSystem 返回 false（查父目录是否存在/可写、路径是否正斜杠）';
    } else {
      rec.err = '制造商文件对象为 undefined（工程数据可能不满足导出校验）';
    }
  } catch (e) {
    rec.err = String(e);
  }
  result.exports.push(rec);
}

await exportOne('BOM', 'BOM.xlsx', () => eda.pcb_ManufactureData.getBomFile('BOM', 'xlsx'));
await exportOne('网表', 'Netlist.net', () => eda.pcb_ManufactureData.getNetlistFile('Netlist', 'JLCEDA'));
await exportOne('Gerber', 'Gerber.zip', () => eda.pcb_ManufactureData.getGerberFile('Gerber'));

result.ok = result.exports.length === 3 && result.exports.every((r) => r.got && r.saved);
return result;
