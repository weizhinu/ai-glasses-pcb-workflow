# tests/ — 三个可运行测试案例统一运行说明

> 建立：2026-12-14 11:4x（窗口1，TASK-028）。汇总三脚本 + 两配套 JS 的安装/前置/命令/预期/成立条件/失败处理成一张表，口径与仓库根 `README.md` §测试案例一致、不冲突。
> 三个脚本已于 2026-12-14 TASK-014 从占位坐实为可运行并在 Git Bash 真跑留证；**真工程 ERC/DRC=0 与制造文件完整性待 12/28 现场验证**，不虚勾 [README §测试案例、TASK-014]。

## 一、环境前置（通用）
- 嘉立创EDA专业版 **V4.1.93+**（`getDrcResult`/`checkDetailed` 等 DRC 详细接口所需；doctor 连通仅需 V4.1.70+）[README §测试案例、TASK-014]。
- `lceda-pro` CLI 加入 PATH（本机装于 `D:\lceda-pro\`，未进 PATH 时用完整路径 `D:\lceda-pro\lceda-pro.exe`）[README、项目口径]。
- **Git Bash** 运行（PowerShell 抓不到 CLI 标准输出；或用 `| Out-String`）[指南§8.1、prompts/00]。
- 先打开**一个编辑器窗口**：`doctor` 须 `connected:true` 才算端点就绪 [prompts/00、TASK-008]。

## 二、三脚本一览表（安装/前置/命令/预期/成立条件/失败处理）

| 脚本 | 用途 | 前置 | 运行命令 | 预期结果 | 成立条件 | 失败处理 |
|---|---|---|---|---|---|---|
| `test_01_project_created.sh` | 工程可被 CLI 打开并识别（环境类） | 装EDA+CLI、编辑器窗口已开 | `bash tests/test_01_project_created.sh` | doctor ok:true/connected:true；`open` 返回 sessionId；session list 含该工程 | `projects/esp32s3_min_system/esp32s3_min_system.eprj3` 已生成（非 0 字节占位） | doctor ok≠true→[FAIL] 退1；connected:false 或工程为占位→[待核实] 退0（不误判）；[TASK-014] |
| `test_02_erc_drc_clean.sh` | ERC/DRC 清零（设计质量类） | 测试1通过；工程已生成原理图+PCB；需 sessionId | `bash tests/test_02_erc_drc_clean.sh <sessionId>` | 顶层 ok:true + `value.ok:true` → ERC 0fatal/0error、DRC passed 且 totalCount=0、failedItems=0 → [PASS] 退0 | 配套 `erc_drc_check.js` 存在；勿用 origin:user 会话 | 退1=[FAIL] 业务未清零；退2=[待核实] 前置不满足；failedItems>0=检查不完整(K4)不放宽；明细看 value.erc/drc/notes |
| `test_03_fab_outputs_exist.sh` | 制造文件完整导出（交付类） | 测试2通过；需 sessionId + 导出目录 | `bash tests/test_03_fab_outputs_exist.sh <sessionId> [exportDir]` | invoke value.ok:true + `exports/` 下 BOM.xlsx/Netlist.net/Gerber.zip 存在且非空 → [PASS] 退0 | 工程已生成 PCB；exportDir 父目录可写；路径用正斜杠绝对路径 | 退1=[FAIL] 导出/落盘失败；saved:false 查父目录/写权限/斜杠；文件齐全≠可打样按 docs/04 核对 |

配套 JS（由 shell 经 `lceda-pro invoke --code-file` 调用，不单独运行）：
- `erc_drc_check.js`：ERC/DRC 判定，调用 `SCH_Drc.check` / `PCB_Drc.check` / `PCB_Drc.getDrcResult`（API 名由 `doc api` 一手实证 [TASK-014]）。
- `export_fab.js`：制造导出，调用 `getBomFile` / `getNetlistFile` / `getGerberFile` + `SYS_FileSystem.saveFileToFileSystem(uri, fileData)` [TASK-014]。

## 三、sessionId 获取与会话卫生
- **获取**：`lceda-pro open --path <工程.eprj3> --headless true` 返回 JSON，取 `value.sessionId`（或从 test_01 的 open 输出取）[README、TASK-014]。
- **headless 专用**：测试用独立 headless 会话；**禁止用 `origin:user` 用户自己开的会话跑测试**（AI 不碰用户会话）[TASK-008、README]。
- **回收**：脚本内/跑完 `lceda-pro session close --session <id> --destroy`；不泄漏编辑器窗口 [TASK-014]。
- 关键命令查顶层 `ok`，`invoke` 还要核 `value` 业务结果与磁盘产物——`ok:true` 仅代表 JS 执行完 ≠ 业务成功 [指南§8.1、docs/06]。

## 四、真跑证据（如实，不伪造）
| 脚本 | 真跑结论 | 证据 |
|---|---|---|
| test_01 | doctor 真连通；open/session list 判据就绪 | TASK-014、`中控/成果/窗口1_TASK-014.md` |
| test_02 | 对有 1 项 DRC 错误的练习工程**如实判 FAIL**（未硬编码 PASS，验证判定可靠） | TASK-014 |
| test_03 | 三件制造文件真实导出判 PASS（网表 components:{} 空属 K3，真工程待验） | TASK-014、docs/06 §1.1（Gerber 4327B/BOM/网表实测） |
| 真工程 ERC/DRC=0 | ⏳待 12/28 GUI 许愿生成后判定（脚本就绪、结果未出，不虚勾） | README 验收表、docs/09 |

> 通过分级铁律：测试通过 ≠ 审核通过 ≠ 用户验收 ≠ 正式交付；文件存在 ≠ 可打样 [AGENTS §9、docs/04]。

## 五、出处
[README]=仓库根 README.md §测试案例（口径一致）；[TASK-014]=`中控/成果/窗口1_TASK-014.md` 坐实+真跑留证；[docs/06]=CLI能力边界 K1~K5；[docs/09]=ERC=0 判定表；[docs/04]=打样前人工核对清单；[指南§8.1]=ok 字段判读原文。
