/**
 * skill/scripts/run_workflow.js —— 工作流入口编排（在 editor 会话内经 `invoke --code-file` 运行）
 *
 * 做什么：把「打开工程 → 等待工程树 → 逐 PCB 导出 BOM/网表/Gerber → 回读网表 components 非空」
 * 串成一次可跑的编排，产出结构化 result（不硬编码 PASS，业务结论看 value.ok 与磁盘产物）。
 *
 * 出处（2026-12-14 现场 `lceda-pro doc api` 实查，非编造）：
 *   - DMT_Project.getCurrentProjectInfo() → IDMT_ProjectItem   [doc api：取 projectId 的入口、params:[]]
 *   - DMT_Project.openProject(projectUuid) → boolean          [doc api DMT_Project.openProject]
 *   - DMT_Project.waitForReady(undefined, ms) → boolean        [doc api remarks：工程树异步刷新]
 *   - DMT_Pcb.getAllPcbsInfo() / DMT_EditorControl.openDocument(uuid) / waitForDocumentReady(tabId, ms)
 *   - PCB_ManufactureData.getBomFile/getNetlistFile/getGerberFile → File|undefined
 *   - SYS_FileSystem.saveFileToFileSystem(uri, fileData) → boolean
 * 使用：lceda-pro invoke --session <SID> --code-file <本文件> --args '<JSON>' --timeout 120000
 *       __CLI__.args = { outDir }（outDir 正斜杠完整路径、以 / 结尾、父目录须已存在）
 *       projectUuid 由 getCurrentProjectInfo() 从当前已打开工程取（open --path 打开），不靠外部传。
 * 边界：只读导出，不生成/修改电路；顶层 ok:true 仅代表 JS 跑完，业务结论看 value.ok。
 */
const a = __CLI__.args || {};
const outDir = a.outDir || '';
const result = {
  step: 'start', projectUuid: null, outDir,
  opened: false, ready: false, pcb: null,
  exports: [], netlistComponents: null, ok: false, notes: []
};

function bad(msg) { result.notes.push(msg); result.step = 'abort'; return result; }
if (!outDir || outDir.slice(-1) !== '/') return bad('缺少 outDir 或未以 / 结尾（正斜杠完整路径）');

// 工程树异步刷新：open --path 后首轮 waitForReady 常返回 false，需延时重试（2026-12-14 实测：第2轮才 true）
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
try {
  result.step = 'waitForReady';
  for (let i = 0; i < 6; i++) {
    result.ready = await eda.dmt_Project.waitForReady(undefined, 15000);
    if (result.ready) { result.readyAttempts = i + 1; break; }
    await sleep(1500);
  }
  if (!result.ready) result.notes.push('工程树 waitForReady 6 次仍 false，后续列表可能不完整（不跳过，继续尝试）');

  result.step = 'getCurrentProjectInfo';
  const info = await eda.dmt_Project.getCurrentProjectInfo();
  result.projectUuid = info && info.uuid;
  result.projectName = info && info.name;
  if (!result.projectUuid) return bad('getCurrentProjectInfo 返回 undefined（工程树未就绪或未经 open --path 打开）');
  result.opened = true; // open --path 已打开工程；本步不再调 openProject（避免丢未保存变更）

  result.step = 'selectPcb';
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  if (!pcbs || !pcbs.length) return bad('工程内无 PCB，无法导出');
  // 一个工程可能有多块 PCB（如 ESP32 工程 PCB1 空、PCB2 有 18 颗元件）。
  // 遍历每块 PCB，导出网表读 components 数，选非空的作为正式导出对象——避免误选空板误判 K3。
  result.pcbCandidates = [];
  let chosen = null;
  for (const p of pcbs) {
    const rec = { name: p.name, uuid: p.uuid, ready: false, components: null };
    try {
      const tabId = await eda.dmt_EditorControl.openDocument(p.uuid);
      rec.ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
      if (rec.ready) {
        const f = await eda.pcb_ManufactureData.getNetlistFile('probe', 'JLCEDA');
        if (f && typeof f.text === 'function') {
          try {
            const j = JSON.parse(await f.text());
            rec.components = Object.keys((j && j.components) || {}).length;
          } catch (e) { rec.componentsErr = String(e); }
        }
      }
    } catch (e) { rec.err = String(e); }
    result.pcbCandidates.push(rec);
    if (!chosen && rec.ready && rec.components > 0) chosen = p;
  }
  // 没有非空板时退回第一块 ready 的板，如实让 shell 侧 components 回读判 FAIL（不伪造）
  if (!chosen) chosen = pcbs.find((p, i) => result.pcbCandidates[i] && result.pcbCandidates[i].ready) || pcbs[0];
  result.pcb = chosen.name;
  result.pcbComponents = (result.pcbCandidates.find((c) => c.uuid === chosen.uuid) || {}).components;
  result.notes.push('选板：' + result.pcbCandidates.map((c) => c.name + '=' + (c.components === null ? '?' : c.components)).join(', ') + ' → 选 ' + result.pcb);
} catch (e) {
  return bad('打开/选板阶段异常 ' + String(e));
}

async function exportOne(label, fileName, makeFile) {
  const rec = { label, fileName, got: false, saved: false, size: null, err: '' };
  try {
    const f = await makeFile();
    if (f) {
      rec.got = true; rec.size = f.size;
      rec.saved = await eda.sys_FileSystem.saveFileToFileSystem(outDir + fileName, f);
      if (!rec.saved) rec.err = 'saveFileToFileSystem=false（查父目录/写权限/正斜杠路径）';
    } else {
      rec.err = '文件对象 undefined（工程数据可能不满足导出校验）';
    }
  } catch (e) { rec.err = String(e); }
  result.exports.push(rec);
}

try {
  result.step = 'export';
  await exportOne('BOM', 'BOM.xlsx', () => eda.pcb_ManufactureData.getBomFile('BOM', 'xlsx'));
  await exportOne('网表', 'Netlist.net', () => eda.pcb_ManufactureData.getNetlistFile('Netlist', 'JLCEDA'));
  await exportOne('Gerber', 'Gerber.zip', () => eda.pcb_ManufactureData.getGerberFile('Gerber'));
} catch (e) {
  return bad('导出阶段异常 ' + String(e));
}

// 回读网表 components：磁盘产物由 shell 侧 python 解析；此处给出导出是否成功的业务门禁
result.step = 'verify';
const allSaved = result.exports.length === 3 && result.exports.every((r) => r.got && r.saved);
result.ok = !!(result.opened && result.pcb && allSaved);
if (!result.ok) result.notes.push('三件未全部落盘，见 exports[].err；网表 components 非空须在 shell 侧回读确认');
else result.notes.push('三件已落盘；下一步 shell 侧回读 Netlist.net 的 components（非空才算电路同步成功，空={}=K3）');
return result;
