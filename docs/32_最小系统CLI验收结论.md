# 32 最小系统 CLI 验收结论 —— 制造文件导出 + PCB DRC（轮13 / TASK-047）

- 执行窗口：窗口1 ｜ 日期：2026-12-14 15:3x ｜ 任务：TASK-047（依赖 TASK-046，eprj3 已落仓库）
- 一句话结论：**CLI 验收全链路 PASS**——打开 TASK-046 仓库工程 → `PCB_Drc.checkDetailed` 初判 `Netlist Error`（K3），用 `importChanges(force:true)` 强制同步后 **PCB 元件 0→10、PCB DRC `state:passed`/`totalCount:0`**；导出 BOM/网表/Gerber 三件制造文件到仓库 `exports/`，逐件磁盘实证合格（BOM 10 料号行非空、网表 28921B components 齐、Gerber zip 14 条目）。**这攻克了 TASK-008 悬置的 K3（原理图→PCB 不同步）卡点。** 结论：**达到「可人工核对」程度，但「可打样=否」**——ERC 仍有 docs/31 §五的悬空脚/超框警告、docs/30 红项（模组料号/电源选型/天线 DXF）未收口、须本人拍板。

> 本文是 TASK-047 的**验收结论**：逐环节命令/判据/真实结果/FAIL 归类/可打样判定，出处与证据齐，不虚勾、不硬编码 PASS。

---

## 一、前置与环境

- 前置：TASK-046 的 eprj3 已落仓库 `projects/esp32s3_min_system/esp32s3_min_system.eprj3/`（✅完成）。
- 会话：新开 headless 会话 `cb8c3217…` 打开仓库副本；工程首次打开工程树异步为空，经 `waitForReady` 后回读到 Board1/Board2；全程未碰用户会话 `9b284d40`（alive）。
- 工程 uuid：`39ee5af62ede6c1d526f5e820a5f95be8afb9ade3663aa518cb390b309609882`（仓库副本重开 uuid，属预期）；PCB2 uuid `afe2b3651de466df`。

## 二、验收环节逐条（命令 + 判据 + 真实结果 + FAIL 归类）

依据 docs/08 §3 + docs/09 序1~9。

| 环节 | 命令/API | 判据 | 真实结果 | 判定 |
|---|---|---|---|---|
| 1 打开工程 | `open --path <仓库副本> --headless true` | 返回 sessionId、path 正确 | sid cb8c3217…、path=仓库副本 ✅ | PASS |
| 2 工程就绪 | `dmt_Project.waitForReady(uuid)` | 回读板子非空 | 首次 boards=[]（异步），等待后 Board1(Schematic1/PCB1)、Board2(Schematic2/PCB2) ✅ | PASS |
| 3 打开 PCB 文档 | `dmt_EditorControl.openDocument("afe2b365…")` + `waitForDocumentReady` | ready:true | open 返回 `afe2b365…@39ee5af6…`、ready:true ✅ | PASS |
| 4 PCB DRC（初判） | `pcb_Drc.checkDetailed({includeGroups:true})` | state=passed 且 totalCount=0 | **state:"failed", totalCount:1, failedItems:0**，唯一违规 `Import Changes / Netlist Error`："PCB and schematic netlist does not match" → **K3** | FAIL→已修 |
| 5 修复 K3 | `pcb_Document.importChanges(undefined, true)` | 回读 PCB 元件数 >0 | imported:true（3059ms）；等待 2.5s 后 `pcb_PrimitiveComponent.getAll()` = **10 颗**（C1~C4/D1/D2/J1/U1/U2/U3）✅ | PASS |
| 6 PCB DRC（复判） | `pcb_Drc.checkDetailed({includeGroups:true})` | state=passed 且 totalCount=0 | **state:"passed", totalCount:0, failedItems:0, violations:[]** ✅ | PASS |
| 7 导出 BOM | `pcb_ManufactureData.getBomFile("...BOM","csv")` + `sys_FileSystem.saveFileToFileSystem(完整路径, f)` | saved:true + 磁盘非空 + 非仅表头 | ok:true，size 1692B；磁盘 CSV **10 行**（表头+9 料号行），含 U1 C2913201/U2 CH340C/U3 AMS1117 等全部 10 颗 ✅ | PASS |
| 8 导出网表 | `getNetlistFile("...Netlist","JLCEDA")` + save | saved:true + 磁盘非空 + components 非空 | ok:true，size 28921B；磁盘 .net 含全部位号+料号（C2913201/C84681/C2891839…）✅（远大于 TASK-008 空网表 847B） | PASS |
| 9 导出 Gerber | `getGerberFile("...Gerber", false, "mm")` + save | saved:true + zip 多条目 | ok:true，type=application/zip，size 19054B；磁盘 zip **14 条目**（GTL/GBL/GTO/GBO/GTS/GBS/GTP/GKO/GDL/GDD + Drill_PTH/NPTH + FlyingProbe + 下单必读）✅ | PASS |
| 10 持久化 | `pcb_Document.save()` | saved:true + PCB2 文件增长 | saved:true；仓库副本 `pcb/PCB2.epcb2` 增长至 434430B（10 元件同步写入）✅ | PASS |
| 11 会话回收 | `session close --session cb8c3217… --destroy` | closed | status:closed ✅；用户会话未碰 | PASS |

## 三、FAIL 归类与处置

- **唯一 FAIL（环节4）**：PCB DRC `Netlist Error`——归类 **K3（原理图→PCB 不同步）**，非参数错误、非造假。
- **处置**：`importChanges(force:true)`（docs 明确无头会话须 force 跳过确认并等待导入完成）→ PCB 元件 0→10 → 复判 DRC `passed`/0。**这是 TASK-008 当时 `importChanges` 未 force 导致 PCB 元件仍 0 的根因修复**，可回写 docs/06 K3 处置法。
- **无其他 FAIL**：BOM/网表/Gerber 三件均真实非空、与器件清单一致。

## 四、可打样判定（诚实分级）

| 判据 | 状态 | 出处 |
|---|---|---|
| PCB DRC = 0 违规 | ✅ 已达（passed/totalCount:0） | 本单环节6 |
| 三件制造文件可导出且非空 | ✅ 已达 | 本单环节7~9 |
| 原理图 ERC = 0（无 warning） | ❌ 未达——悬空脚 + 超框 warning（引脚级参数未坐实不臆造连线） | docs/31 §五、docs/26 U1~U7 |
| docs/30 红项收口 | ❌ 未收口——模组料号拍板 / 电源选型温升 / 天线 DXF | docs/30 |
| 本人拍板定料 / GUI 核对 | ❌ 待本人 | 指南 §9.2、docs/24/25 |

**结论：可人工核对 = 是；可打样 = 否（待 docs/30 红项收口 + ERC 清零 + 本人拍板）；量产 = 否（打样都未开始）。** 测试通过 ≠ 审核通过 ≠ 用户验收 ≠ 正式交付（AGENTS §9，不跳级）。

## 五、交付产物清单

| 文件 | 路径 | 实证 |
|---|---|---|
| BOM | `ai-glasses-pcb-workflow/exports/ESP32S3_MinSystem_BOM.csv` | 1692B / 10 行 / 9 料号 |
| 网表 | `ai-glasses-pcb-workflow/exports/ESP32S3_MinSystem_Netlist.net` | 28921B / components 齐 |
| Gerber | `ai-glasses-pcb-workflow/exports/ESP32S3_MinSystem_Gerber.zip` | 19054B / 14 条目 |
| 工程（副本，已同步PCB） | `ai-glasses-pcb-workflow/projects/esp32s3_min_system/esp32s3_min_system.eprj3/` | PCB2.epcb2 434430B / 10 元件 |
| 本报告 | `ai-glasses-pcb-workflow/docs/32_最小系统CLI验收结论.md` | — |

## 六、红线守

- 未 git 写/commit/push/设 remote、未外发、未登录、未下单付款、未做假结果。
- DRC 初判 FAIL 如实记录并归类 K3、修复后复判 passed——不隐藏初判、不硬编码 PASS。
- 只写地盘：docs/32 + exports/ 三件 + 仓库工程 PCB 同步（TASK-046 交付物的必要收口）；未碰权威指南/README/docs/01~31。
- 未碰用户会话；自建会话 `--destroy` 回收、复查 closed；单文件单写手。

## 七、交窗口零 / 出处

- **交窗口零**：①K3 修复法（`importChanges(force:true)`）建议回写 docs/06 卡点处置；②本轮 046+047 两单产物（工程 + exports 三件 + docs/31/32）仅本地未提交，是否连续 commit 须用户逐次授权（git 写不在本轮授权内）；③可打样判定=否，红项见 docs/30。
- 出处：任务板轮13 TASK-047；docs/08 §3、docs/09 序1~9；TASK-046 docs/31；官方 API `pcb_Drc.checkDetailed`/`pcb_Document.importChanges`/`pcb_ManufactureData.getBomFile/getNetlistFile/getGerberFile`/`sys_FileSystem.saveFileToFileSystem` 真实签名（本会话 `doc api` 查得）。
