> 【权威源】本文件逐字复制自本仓库 docs/56_ERC悬空脚坐实实录.md（TASK-070 ERC 悬空脚坐实真跑实录）。在仓库内可按路径核对原文；脱离本包亦可独立使用。
> 【生成】2026-12-16 专业判断全权授权后，执行窗口 NC 逐脚坐实 + 落盘双链路实证 + 72 脚三类分治实录；账户名已脱敏为 <用户名>。

# docs/56 ERC 悬空脚坐实实录（TASK-070 · 2026-12-16 14:2x）

> 权威源：本文件。skill 内嵌副本见 `skill/references/59_ERC悬空脚坐实实录.md`（逐字一致 + 权威源锚点）。
> 目标板：`projects/ai_glasses_mainboard/AIGlasses_v2.eprj3` / 原理图 Schematic2·P1。
> 会话：独立 headless（先后 `45863d7a`/`01d5509e`）；doctor 全绿；用户会话 `d1acf231`（alive）未碰，收尾 destroy 复查 closed。

## 1. 任务前提与实际基线

任务书 TASK-070 称「CHECKFLOATPIN 3」=3 个脚。**实测推翻口径**：ERC `CHECKFLOATPIN 3` 是 **3 组共 72 个悬空脚**（组 30/30/12），远非 3 脚。任务书量级低估，本单按 72 脚实盘处置，不沿用「3 脚」旧口径（同 K46 精神：任务书前提以实测为准）。

依赖 TASK-069 已完成（DRC 69 如实判不可打样）；本单只动原理图 NC 标记，不碰 PCB 布线、不放宽 DRC 判据。

## 2. 逐脚依据分类（docs/48 §5 + docs/49 §1，不臆造）

按官方册 strapping/USB/UART/Octal-PSRAM 硬约束 + 19 器件符号脚位 + docs/49 七项自主决断，把 72 脚分三类：

| 类别 | 处置 | 数量 | 依据 |
|---|---|---|---|
| A 类·明确有意悬空 | 标 NC（`setNoConnect true`） | 28 脚（含先行单测 U2.7） | U1 未用 IO（IO19/20/3/46/45/35~42）、U2 MODEM 脚（NC/OUT#/CTS#/DSR#/RI#/DCD#/DTR#/RTS#/R232）、U2.7、J1 SBU1/SBU2、D1(K/A) 信号二极管留空注释、SW1.3/4、H1.1、C1.2/C2.2 等 |
| B 类·应接线（有依据但需布线） | 标「待接线」不标 NC | U2.5(D+)/U2.6(D-)→J1 USB、J1 DP/DN 等 | docs/48 USB-UART 桥接、USB 数据对；受 TASK-069 DRC 瓶颈制约，未在原理图层臆造 NC |
| C 类·待确认（查不到或不臆造） | 标「待确认 + 原因 + 查法」 | 余下脚 | U3/U4 电源/信号脚、J3 扩展排针各脚、部分 U1 IO——无确证用途，不标 NC 不接线 |

**关键判断**：对 strapping 脚（GPIO0/3/45/46）、USB（GPIO19/20）、UART0（43/44）、Octal-PSRAM 占用（26~37）**绝不乱标 NC**；只对「符号本身就标 NC / 明确未用 MODEM / 有意留空」的脚坐实。

## 3. NC 坐实实证（CLI + 磁盘双证据）

用 `eda.sch_SourcePin.setNoConnect({projectId, schematicName:'Schematic2', pageName:'P1', primitiveId, pinId, noConnect:true})` 逐脚标记：

- **先行单测**（U2.7）：`before floating=72 after=71`，证明 NC 有效，但**必须同时等画布一致 + 落盘就绪**（见 §4 / K50）。
- **批量坐实**：A 类 28 脚全部 `applied`、`failed` 空；两条链路都等（`waitForAllDocsConsistent` ok + `waitForPersistReady` ok）；ERC **71→43**（正好降 28）。
- **磁盘落盘**：`Schematic2/P1.esch2` 从备份 1025470B → 1036587B（+11117B），NC 标记真实写盘。
- **重开会话复核**（K46 教训）：关会话后重开全新 headless `01d5509e`，ERC 仍 **43**（2 组 30/13）、persist 队列空——**落盘持久性坐实**，非瞬时假象。

## 4. 新坑 K50：NC 标记「落盘与画布是两条独立链路」

TASK-051 曾标 NC 但 ERC 仍报，一度怀疑 NC 无效。**本单坐实根因**：`SCH_SourcePin` 官方文档明确——**落盘与画布更新是两条独立链路**：

- `waitForAllDocsConsistent()` 只更新**画布**（ERC 检查读到画布态，72→71）；
- 真正写**磁盘**需 `waitForPersistReady()`；
- 二者**都必须等**，且最终以**重开会话 ERC 复核**为准（`setNoConnect` ok:true 不等于落盘成功）。

→ 防复发：凡 `setNoConnect`/原理图图元属性改动，一律 `setNoConnect` + `waitForAllDocsConsistent` + `waitForPersistReady` + **关会话重开复核 ERC 计数**，四步缺一不可。

## 5. 最终判定（诚实分级）

| 层 | 结论 |
|---|---|
| A 类悬空脚坐实 | ✅ 完成：28 脚标 NC 落盘、ERC 72→43（重开会话复核持久） |
| 任务书「CHECKFLOATPIN 3」 | ⚠️ 口径推翻：实为 3 组 72 脚，非 3 脚 |
| 剩余 43 脚 | ⚠️ 如实列 B 类（应接线，受 DRC 瓶颈）+ C 类（待确认），**未在原理图层臆造 NC/接线、不代拍板** |
| ERC 悬空清零 | ❌ 未清零（43 脚仍悬空）：须实物/依据确认后接线或标 NC，属后续接线单 |
| 可打样 | ❌ **否**。ERC 悬空未清零 + DRC 69（TASK-069），如实判「可人工核对、不可打样」，不放宽断言、不硬编码 PASS |

## 6. 收尾与红线

- 会话全 destroy 复查 closed（45863d7a/01d5509e），用户会话 `d1acf231` 未碰；改前备份 `.workbuddy/archive/TASK-070_工程备份_20261216/`（15 文件）。
- 未改权威指南；未虚勾可打样；未放宽断言；未 git 写（commit/push 按 §8 由窗口零复核后统一外发）。
- 打样前实物核对（OLED 丝印/OV2640 脚序）与签字/下单/付款仍须用户本人。
- 后续：剩余 43 脚（B 类应接线受 DRC 瓶颈、C 类待确认）须依据坐实后另开接线单；DRC=0 须重排布局/4 层板/埋盲孔（另决策）。K29 本单未占用；精炼闸门⏳未触发。

## 7. 新增坑（K50，已反哺 skill）

- **K50** `setNoConnect`/原理图图元属性改动后，落盘与画布是两条独立链路：`waitForAllDocsConsistent` 只更新画布、`waitForPersistReady` 才写盘，`setNoConnect ok:true` 不等于落盘；必须四步（setNoConnect + 双 wait + 重开会话复核 ERC 计数），否则 TASK-051 式「标了 NC 但 ERC 仍报」复发。
