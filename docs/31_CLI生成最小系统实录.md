# 31 CLI 逐图元生成 ESP32-S3 最小系统 —— 实录（轮13 / TASK-046）

- 执行窗口：窗口1 ｜ 日期：2026-12-14 15:2x ｜ 任务：TASK-046（轮13主单，GUI 路线证伪→转 CLI 路线B）
- 一句话结论：**CLI 逐图元生成全链路跑通**——用 Source 系列 API 在裸 headless 会话建工程、放 10 颗可坐实器件、原理图/PCB/panel 源文件 `format validate` 全部 `error:0`、网表 `components` 非空（U1 完整料号属性在列）、工程已落盘赛事仓库 `projects/esp32s3_min_system/` 且可被 CLI 重新打开。**但 ERC 未达 0 警告**：10 颗器件引脚全部悬空（CHECKFLOATPIN）、部分器件超出图框（OBJECTOUTSIDESHEET）——这是"引脚级参数未坐实（docs/26 U1~U7）时不臆造连线"的诚实结果，**不伪造 PASS、不放宽断言**。本工程达到"可人工核对"程度，**不等于可打样**（打样仍须 docs/30 红项收口 + 本人拍板）。

> 本文件是 TASK-046 的**过程实录**：命令序列 + 真实返回 + 放件清单 + ERC/DRC 判读 + 待确认项 + 卡点，逐条标出处、不虚勾。制造文件导出与 CLI 验收结论属 TASK-047，见 docs/32（另一单）。

---

## 一、开场自检与路线依据

| 项 | 真实结果 | 出处 |
|---|---|---|
| `D:\lceda-pro\lceda-pro.exe doctor` | `ok:true` / `connected:true` / `versionMatch:true` / `resultChannel:true` / `bridgeVersion 4.1.128.eafc08c8` / durationMs 1138 | 本窗口实测 |
| 运行模式 | `HALF_OFFLINE` | `mode query` |
| 用户会话 | `9b284d40…`（标题 ESP32最小系统demo）`alive`，全程未碰；自建会话均 headless | `session list` 前后比对 |
| 路线 | **路线 B（CLI 逐图元生成）**——GUI 内置 AI 一句话生成前提在本机证伪（窗口零 15:0x 实测），CLI 无 NL→电路单一 API（K1，docs/06、TASK-008 实证），改用静态图元 API 组合 | 任务板轮13建单背景；docs/06 K1 |

## 二、先查后动：API 探测（不凭记忆猜参数）

全部通过 `doc api` 查得真实签名与 example，再调用：

| 用途 | API（callPath） | 关键约束（摘自 remarks） |
|---|---|---|
| 建工程 | `dmt_Project.createProject` | 不初始化文档、显式建板子；工程名仅 `a-zA-Z0-9-`；fileFormat 传枚举值 `eprj3` |
| 打开工程 | `dmt_Project.openProject` | 仅打开不激活文档；画布 API 前置需 `openDocument`+`waitForDocumentReady` |
| 工程就绪 | `dmt_Project.waitForReady` | 工程树异步，读写旧数据时先等待 |
| 建板子 | `dmt_Board.createBoard` | 无参则自动建一对原理图/PCB 并关联 |
| 批量搜器件 | `lib_Device.batchSearchDevices` | ⚠️本环境半离线报 `result.lists is not an array`（INTERNAL_ERROR），回退单词 `search` |
| 搜器件 | `lib_Device.search` | 模糊搜索，冷启动 2s 内可能抛 DOCUMENT_NOT_READY |
| 放件（写盘） | `sch_SourcePrimitiveComponent.add` | **直接操作源数据、无需打开图页、不触发渲染**；强制异步落盘；`x/y` 是锚点非外形中心 |
| 持久化等待 | `sch_SourceDocument.waitForPersistReady` | 关工程/交付前必调，等真正落盘 |
| 画布一致 | `sch_Document.waitForAllDocsConsistent` | 写 Source 后读网表/DRC 前调，避免旧快照 |
| 打开图页 | `dmt_EditorControl.openDocument` / `waitForDocumentReady` | 传 documentUuid（图页 uuid） |
| 网表 | `sch_Netlist.getNetlist` | type 传 `JLCEDA`；合法但取不到返回空串 |
| 原理图 DRC | `sch_Drc.check` | 三参 (strict, userInterface, includeVerboseError)；strict=true 时 warning 计入不通过 |
| 格式校验 | CLI `format validate --file` | error>0 即 ok:false |

## 三、执行时间线与真实返回

| 步骤 | 命令/调用（摘要） | 真实返回 |
|---|---|---|
| 1 开裸会话 | `open --headless true` | sid `8dcd8953…`，path 空 |
| 2 建工程 | `dmt_Project.createProject("ESP32最小系统demo_")` | uuid `b3e3c9c3a54e10d9d130060177c87a7015ed82cd2bf4cc06245f94d24cd6af5c`（一次成功；先前带 projectName 参数的一次调用返回 undefined、未建成，已留痕） |
| 3 激活工程 | `dmt_Project.openProject(uuid)` | `ok:true`；`getCurrentProjectInfo` 回读 name=`ESP32最小系统demo_` |
| 4 建板子 | `dmt_Board.createBoard()` | `Board2`；`getAllBoardsInfo` 回读两块板：Board1(Schematic1/PCB1)、Board2(Schematic2/PCB2) |
| 5 选图页 | `openDocument("1adc8ce51b612755")` + `waitForDocumentReady` + `waitForAllDocsConsistent` | open 返回 `1adc8ce5…@b3e3c9c3…`；ready:true；consistent ok:true / timeout:false |
| 6 放件 | `sch_SourcePrimitiveComponent.add`（10 次，见 §四） | 10/10 `ok:true`，各返回 primitiveId + designator；批量 9 颗 durationMs 2957（**未触发 TASK-008 的 180s 超时**） |
| 7 持久化 | `sch_SourceDocument.waitForPersistReady` | done:true |
| 8 取网表 | `sch_Netlist.getNetlist("JLCEDA")` | 非空，`components.gge1` = U1 ESP32-S3-WROOM-1-N8R8，含 Supplier Part `C2913201`、Manufacturer Part、Footprint `SMD,25.5x18mm` 等完整属性 |
| 9 DRC | `sch_Drc.check(true,false,true)` / `check(true,false,false)` | 布尔判定 `false`；详细数组全为 `warn`（OBJECTOUTSIDESHEET ×10、CHECKFLOATPIN 若干），**0 error / 0 fatal** |
| 10 格式校验 | `format validate` 四个源文件 | 全部 `ok:true`、`error:0`（仅 COMPANION_MISSING/REF_UNVERIFIABLE warning/info） |
| 11 落盘仓库 | `cp -r 工作区工程/. → 仓库 projects/esp32s3_min_system/esp32s3_min_system.eprj3/` | 复制成功，保留 .gitkeep 与工作区原件（K5 双路径、不删原件） |
| 12 仓库副本复核 | `format validate` 副本 Schematic2 + 新 headless 会话 `open --path` 副本 | validate error:0 / records 1519；open 返回 sid `dd33a7a5…`；副本内 `getCurrentProjectInfo` name=`ESP32最小系统demo_`、两块板齐全 → **仓库路径工程真实可用** |
| 13 会话回收 | `session close --session <自建sid> --destroy` ×2（外加先前空目录 sid `a58750c4` 已回收） | 3 个自建会话全 `closed`；用户会话 `9b284d40` 仍 alive 未碰 |

## 四、放件清单（10 颗，全部 ok:true）

| 位号 | 器件名（库内 name） | Supplier | 锚点(x,y) | primitiveId | 坐实/待确认口径 |
|---|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1-N8R8 | C2913201 | (4000,3000) | 73f1e735ed64c16b | ✅坐实料号 [M]Table1-1 / docs/10 §1；最终采购待用户拍板 |
| U2 | CH340C | C84681 | (2000,2000) | bb624ba0e1c1b0a3 | ⚠️候选桥接芯片（docs/26 §二 USB-UART 料号未坐实、标"如 CH340C/CP2102N 类"），**本放件为占位候选，非拍板定料** |
| U3 | AMS1117-3.3 | C2891839 | (2000,4000) | 024a13529701b96d | ⚠️次选 LDO 方向（docs/12 §1.2/§4，首选 TPS62172 DC-DC、次选大封装 AMS1117）；**最终电源选型待拍板** |
| J1 | Type-C-16P | C9900216560 | (600,2000) | 76a40b94aa0e1f03 | ✅Type-C 座（指南 §9.1）；具体型号 16P 待定料 |
| C1/C2 | 100nF | C9900015256 | (3200,1800)/(3200,2100) | bb3adb8a…/0f937697… | ✅去耦 0.1µF（docs/12 §2 按电源域，数值坐实、落位待核对） |
| C3 | 1uF50V5x11GF | C49304893 | (3200,2400) | d362648a495cdec9 | ✅1µF（VDD_SPI/模拟域配套，docs/12 §2） |
| C4 | CAP-SMD 4*5 10uF ±10% 16V | C9900020910 | (3200,2700) | 199139f3080fc3f0 | ✅10µF（模拟域/入口储能，docs/12 §2） |
| D1 | 1N4148 | C9900009645 | (2600,4200) | fb8f1039ca395bb6 | ⚠️续流/信号二极管占位（EN/自动下载电路未坐实，docs/26 U2） |
| D2 | LED | C9900015665 | (2600,4500) | 52f0e28cf6046d0a | ⚠️电源指示占位（非坐实必需项） |

> 器件库来源：`lib_Device.search` 在系统库 `libraryUuid=0819f05c4eef4c71ace90d822a990e87` 命中；U2/U3/D1/D2 为**候选/占位**，按 AGENTS §5 与硬件能力文件"不编造、不代拍板"，不作为最终定料。

## 五、ERC/DRC 判读（如实，不虚勾）

- **判据**：`sch_Drc.check(true,…)` 严格模式（warning 计入不通过）→ 布尔 `false`。详细数组 0 error / 0 fatal，全为 `warn`：
  1. `OBJECTOUTSIDESHEET` ×10：10 颗器件锚点/外形超出 A4 图框边界（布局问题，非电气错误）。
  2. `CHECKFLOATPIN`：U1(41 脚)、U2(16 脚)、U3(4 脚)、J1(16 脚)、C1~C4(各2脚)、D1/D2(各2脚) 全部悬空——**因未连线**。
- **为何不连线的诚实说明**：docs/26 §二/§三明确 USB-UART 桥接料号、自动下载电路 DTR/RTS→EN/BOOT、UART0 GPIO、电源芯片 IN/OUT/EN/FB/GND 引脚**全部 🔴待确认**，天线 keepout 精确 mm 待 DXF（U5）。按硬件专家口径"未坐实项标待确认+查法、不臆造引脚、不代拍板"，本单**不臆造连线**（臆造连线会让 DRC 假绿但电气错误，违反不予立项#4"假结果代替真实"）。
- **结论**：工程达到"**可人工核对**"程度（元件/封装/网表齐、源文件 error:0），ERC=0 **未达**，**不等于可打样**。清零条件见 docs/30 红项收口（模组料号拍板/电源选型温升/天线 DXF）+ docs/26 U1~U7 引脚级锁定 + 12/28 真工程连线核对。

## 六、质量检查门（硬件能力文件 §七，逐条）

| # | 检查项 | 本单处置 |
|---|---|---|
| 1 | 电源压差/功耗/温升算过 | 引用 docs/10/12 已坐实（5V→3.3V、0.578~0.850W、θJA 待原厂册）；本单不重算、U3 为候选 |
| 2 | 复位/时钟/BOOT/下载完整 | docs/26 标 EN RC 10k+1µF 坐实、strapping GPIO0/45/46 坐实；自动下载电路🔴待确认，未臆造 |
| 3 | 去耦滤波覆盖 | C1~C4 放置（100nF/1µF/10µF），落位按 docs/12 §2 待核对 |
| 4 | 3.3V/5V 电平确认 | docs/26 已区分；U2 桥接 UVCC/VIO 电平🔴待选定芯片后查册 |
| 5 | ESD/续流/防反接 | D1 占位；具体保护电路未坐实不臆造 |
| 6 | 隔离/爬电/大电流线宽/散热 | 本单为原理图生成阶段，PCB 布局约束见 docs/27；未涉及实际布线 |
| 7 | 标注需查 Datasheet 项 | docs/26 U1~U7、docs/30 红项逐条标 |
| 8 | 测试方法/排查顺序 | 见 docs/13 上电用例、docs/27 DRC 避坑；本单 DRC 如实判 |
| 9 | 未做/未验证如实写待办 | ERC 未达 0、悬空脚、超框、候选料号全部如实标注，无虚勾 |
| 10 | 用户动作 vs AI 动作、打样 vs 量产 | AI 只做 CLI 生成/放件/校验；定料拍板/连线核对/打样/录视频均本人；明确"可人工核对≠可打样≠量产" |

## 七、卡点与待确认（诚实留白）

1. **ERC 未达 0**（0 error 但 10 项超框 warn + 大量悬空脚 warn）——不臆造连线、不放宽断言；清零见 §五。
2. **batchSearchDevices 半离线报错**（`result.lists is not an array`）——回退单词 search 成功；不影响结果，记录为工具链卡点（新 K 项候选，交窗口零判定是否入 docs/06）。
3. **工程 uuid 变化**——工作区源工程 uuid `b3e3c9c3…`，复制到仓库后用 `open --path` 打开重新分配 uuid `39ee5af6…`（eprj3 文件夹工程 uuid 随路径/会话重算）；两处工程内容一致，uuid 不同属预期，不视为异常。
4. **工作区残留一个误建空工程** `C:\Users\<用户名>\Documents\LCEDA-Pro\projects\ESP32最小系统demo\`（无下划线，首次空目录会话尝试时 createProject 误建、无板子无器件）——非本单交付、在工作区非仓库，**未删除**（红线：不擅自清理），交窗口零知悉。
5. **Phase 2**：制造文件导出（BOM/网表/Gerber）与 PCB DRC 结论属 TASK-047，本单未越界。

## 八、红线自证

- 全程完整路径 `D:\lceda-pro\lceda-pro.exe` 调用；**未 git 写**（不 commit/push/设 remote）、未外发、未登录、未下单付款、未做假结果。
- 只写地盘：仓库 `projects/esp32s3_min_system/` 工程 + 本 docs/31；未碰权威指南/README/docs/01~30。
- 未碰用户会话 `9b284d40`；自建会话全 `--destroy` 回收、复查 closed。
- 单文件单写手；候选/占位器件均标注，不代用户拍板；ERC 未达 0 如实写。

## 九、出处

- [任务板] `中控/任务板.md` 轮13 TASK-046（地盘/做什么/验收/红线）。
- [硬件能力] `中控/硬件设计专家能力.md` §三工作原则、§五关键计算、§七检查门、§八禁止事项、§九本项目适配。
- [docs/06] CLI 能力边界与 K1~K5；[docs/10/12] 已坐实参数；[docs/26] 引脚级矩阵 U1~U7；[docs/30] 待确认项收口红黄绿；[docs/13/27] 上电/DRC 排查。
- 官方 API：`lceda-pro doc api`（DMT_Project / DMT_Board / LIB_Device / SCH_SourcePrimitiveComponent / SCH_SourceDocument / SCH_Document / DMT_EditorControl / SCH_Netlist / SCH_Drc）真实签名与 example，本会话逐条查询。
