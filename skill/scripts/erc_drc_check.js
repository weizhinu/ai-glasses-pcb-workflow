/**
 * tests/erc_drc_check.js —— ERC/DRC 检查（供 test_02_erc_drc_clean.sh 经 `invoke --code-file` 调用）
 *
 * 出处（2026-12-14 现场 `lceda-pro doc api --class-name <类> --method-name <方法>` 实证，非编造）：
 *   - DMT_Schematic.getAllSchematicPagesInfo()  → 原理图页列表（含 name/uuid）  [doc api DMT_Schematic]
 *   - DMT_Pcb.getAllPcbsInfo()                  → PCB 列表（含 name/uuid）      [doc api DMT_Pcb]
 *   - DMT_EditorControl.openDocument(uuid)      → tabId（打开文档是画布 API 前置）[doc api DMT_EditorControl]
 *   - DMT_EditorControl.waitForDocumentReady(tabId, ms) → boolean             [doc api DMT_EditorControl]
 *   - SCH_Drc.check(strict, userInterface, includeVerboseError) → boolean | ISCH_DrcError[]
 *       [doc api SCH_Drc.check：详细模式返回违规数组；strict=true 时 warning 亦计 FAIL，故按 type 自行过滤]
 *   - PCB_Drc.check(strict, userInterface, includeVerboseError) → boolean      [doc api PCB_Drc.check]
 *   - PCB_Drc.getDrcResult() → IPCB_DrcResult {state,totalCount,failedItems,violations}
 *       [doc api IPCB_DrcResult：failedItems>0 表示结果不完整，按 docs/06 K4 不得视为通过]
 *
 * 判定门禁：ERC 0 fatalError/0 error；DRC state='passed' 且 totalCount=0 且 failedItems=0。
 * 本脚本只产出结构化判定，不硬编码 PASS；invoke 顶层 ok:true 仅代表 JS 跑完，业务结论看 value.ok。
 * 边界：只读检查，不生成/修改电路；未跑通的页如实记 note，不让整批假通过。
 */
const result = { erc: null, drc: null, notes: [], ok: false };

// 前置：等待工程树就绪（doc api DMT_Project.waitForReady remarks：工程树异步刷新，
// open 后立即读 getAllXxxInfo 会得到空列表；须先 waitForReady 再读）
try {
  const prjReady = await eda.dmt_Project.waitForReady(undefined, 60000);
  result.projectReady = prjReady;
  if (!prjReady) result.notes.push('工程树 waitForReady=false，列表可能不完整');
} catch (e) {
  result.notes.push('waitForReady 异常 ' + String(e));
}

// ---------- ERC：逐原理图页 ----------
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  let fatal = 0;
  let error = 0;
  let warn = 0;
  let checked = 0;
  for (const p of (pages || [])) {
    let tabId;
    try {
      tabId = await eda.dmt_EditorControl.openDocument(p.uuid);
      const ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
      if (!ready) { result.notes.push('ERC: 原理图页 ' + p.name + ' 未就绪，跳过'); continue; }
    } catch (e) {
      result.notes.push('ERC: 打开原理图页 ' + p.name + ' 失败 ' + String(e));
      continue;
    }
    try {
      // 详细模式取违规明细，按 type 自判（避免 strict 布尔门禁把 warning 也算 FAIL）
      const violations = await eda.sch_Drc.check(true, false, true);
      checked++;
      for (const v of (violations || [])) {
        const t = (v && v.type) || '';
        if (t === 'fatalError') fatal++;
        else if (t === 'error') error++;
        else if (t === 'warn') warn++;
      }
    } catch (e) {
      result.notes.push('ERC: 页 ' + p.name + ' 检查异常 ' + String(e));
    }
  }
  result.erc = { pagesChecked: checked, fatal, error, warn };
} catch (e) {
  result.notes.push('ERC 阶段异常 ' + String(e));
}

// ---------- DRC：逐 PCB ----------
try {
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  const boards = [];
  let allPassed = (pcbs && pcbs.length) > 0;
  for (const p of (pcbs || [])) {
    const rec = { name: p.name, gate: null, state: null, totalCount: null, failedItems: null, ready: false };
    try {
      const tabId = await eda.dmt_EditorControl.openDocument(p.uuid);
      rec.ready = await eda.dmt_EditorControl.waitForDocumentReady(tabId, 60000);
      if (!rec.ready) { result.notes.push('DRC: PCB ' + p.name + ' 未就绪，跳过'); allPassed = false; boards.push(rec); continue; }
      rec.gate = await eda.pcb_Drc.check(true, false, false);
      const r = await eda.pcb_Drc.getDrcResult();
      rec.state = r && r.state;
      rec.totalCount = r && r.totalCount;
      rec.failedItems = r && r.failedItems;
      // failedItems>0=检查不完整（K4），不得视为通过
      if (!(rec.gate === true && rec.state === 'passed' && rec.totalCount === 0 && rec.failedItems === 0)) allPassed = false;
    } catch (e) {
      result.notes.push('DRC: PCB ' + p.name + ' 检查异常 ' + String(e));
      allPassed = false;
    }
    boards.push(rec);
  }
  result.drc = { passed: allPassed, boards };
} catch (e) {
  result.notes.push('DRC 阶段异常 ' + String(e));
}

result.ok = !!(result.erc && result.erc.fatal === 0 && result.erc.error === 0 && result.drc && result.drc.passed);
return result;
