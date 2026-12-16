> 【权威源】本文件逐字复制自本仓库 docs/51_信号网布线DRC清零实录.md（TASK-066 信号网布线 + DRC 清零真跑实录）。在仓库内可按路径核对原文；脱离本包亦可独立使用。
> 【生成】2026-12-16 用户全权授权专业判断后，执行窗口移料入框 + 按层判断手工逐网布线 + DRC 69→25 复判实录；账户名已脱敏为 <用户名>。

# docs/51 信号网布线 + DRC 清零实录（TASK-066 · 2026-12-16 13:1x）

> 权威源：本文件。skill 内嵌副本见 `skill/references/54_信号网布线DRC清零实录.md`（逐字一致 + 权威源锚点）。
> 目标板：`projects/ai_glasses_mainboard/AIGlasses_v2.eprj3` / PCB2（uuid `30291e1e84d77d74`）。
> 会话：独立 headless `730ccb18-043f-417c-b6f8-90b291e6d796`；`doctor` 全绿（connected:true / versionMatch:true / resultChannel:true）；用户会话 `4fe6fa3a`(origin:user) 全程未碰，收尾 destroy 复查 closed。

## 1. 背景与基线（先查后动）

TASK-065 完成信号网落地连线后，DRC 仍 **69 项 No Connection**（信号网未在 PCB 上布线）；autoRouting 上一轮两次 0/15、手工直线引入 Safe Spacing，均按 §5 停止。本单目标：元件全部入板框 → 重排/缩跨距 → 逐网布线 → DRC 69→N 如实判。

开场自检 + 基线导出（真实 CLI 返回，脚本 `_t066_baseline.js` / `_t066_diag2.js` / `_t066_diag3.js` / `_t066_export_state.js`）：

| 项目 | 基线值 |
|---|---|
| 板框（PCB2 Board Outline） | 矩形 `R: x=-180, y=-4000, w=4560, h=3950` → 框内 x∈[-180,4380] / y∈[-4000,-50] |
| 器件 | 22 颗；其中 C4/R1/R2 三颗在框外 y≈-8200（TASK-065 补料时落在框外） |
| 焊盘 | 172；走线 80（+3V3 16 / GND 49 / +5V 15，layer1 34 + layer2 46）；过孔 20 |
| DRC | `failed/69`、failedItems=0；按类型 SMD Pad 43 + TH Pad 23 + Via 3；按网络 GND 12 / +3V3 3 + 26 个信号网各 2~3 |
| 69 项跨距 | U2_V3 跨 4678mil、CC1 跨 6120mil（框外料导致）；CAM DVP 并口 15 网 U1(x≈2012~2701) → 连接器(x≈3796~3896) 跨 1400~2300mil |

## 2. 关键决策与分步执行

### 2.1 三颗框外料移入板框（验收项①，先于布线）

落点由 `_t066_plan.py` 网格搜索（避开全部 pad/线/过孔，距关联目标 pad 约 70mil）：

| 器件 | 旧坐标 | 新坐标 | 关联目标 pad |
|---|---|---|---|
| C4 | (9.5, -8340.2) | (1120.2, -3553.0) | U2_V3 (1096.3, -3618.8) |
| R1 | (-127.5, -8180.9) | (105.7, -2122.0) | J1-CC1 (140.7, -2061.4) |
| R2 | (-127.5, -8258.6) | (223.8, -2122.0) | J1-CC2 (258.8, -2061.4) |

`pcb_PrimitiveComponent.modify(id, {x,y})` 三颗全 ok:true，回读坐标一致；`pcb_Document.save()` 成功（saved:true）。验证：22 器件 outside_box=[]、80 线/20 过孔完整保留、无断线。超长跨距从 6120mil→~70mil。

### 2.2 autoRouting 受控测试（失败，3 次累计）

对短距三网 CC1/CC2/U2_V3 调 `pcb_Document.autoRouting({RoutingNets:[...], cornerStyle:0, existingPrimitiveMode:'keep', optimization:1, layers:[1,2]})` → `success:true, totalNetsCount:3, successNetsCount:0, failedNets:全部3, duration:524ms`。加上一轮 2 次（0/15），累计 3 次 autoRouting 全 0/N，按 §5 两次尝试原则停止，转手工布线。

### 2.3 手工布线（核心突破）

先用 `pcb_PrimitiveLine.create(net, layer, sx,sy,ex,ey,width)` 连 CC1 单条验证：DRC 72→70、CC1 违规清零、无 Safe Spacing。随后分批：

| 批次 | 内容 | DRC 变化 |
|---|---|---|
| 批次1 | CC1（短距） | 72→70 |
| 批次2 | CC2 | 70→68 |
| 批次3 | U2_V3 + BOOT + CAM_PCLK（含 2054mil 长距） | 68→62 |
| 批次4（批量16网） | CAM_D2~D9/HREF/RESET/SCL/SDA/VSYNC/XCLK + UART_RXD/TXD | 62→32 |
| 批次5 | CAM_SCL 第三点 + CC1 复查 | 32→30 |
| 批次6 | 4 条安全短距电源地（GND×3 + +3V3×1） | 30→25 |

**最终线数 106**（80 原始 + 26 新增），过孔 20 未增，全部顶层（layer1）直线，线宽 8mil，**全程无 Safe Spacing 违规**。

## 3. 关键认知修正（推翻上一轮 K35 结论）

上一轮 K35 判"密集长跨距信号网无法布线"。本单坐实其根因是**布线净空检查方法错误**，不是跨距本身：

- **按层判断是硬要求**：顶层（layer1）走线只与**同层** line 冲突；layer2 的 GND 横线不构成顶层障碍。上一轮规划器把 layer2 线误算为顶层障碍，导致 24 网中 22 个被误判 BLOCKED。
- **TH pad（layer12）顶/底均可见**：连接器通孔焊盘可从顶层直接走线接入，无需过孔。
- 修正按层判断后，24 网中 **19 个可顶层直线直连**（含 15 个 CAM 网全部、BOOT、UART×2、U2_V3），实测 2054mil 长距直线也安全通过。
- 仅 MIC×3 / OLED×2 五网被 +5V(layer1, y=-1100) 与 +3V3(layer1, y=-1750) 两条横向电源线封锁；底层同位置亦有 GND 横线（y=-1804/-1300），两层都被电源地网格切割。

## 4. 最终判定（诚实分级）

| 层 | 结论 |
|---|---|
| 器件入框 | ✅ 22/22 全部在板框内（前后坐标证据，见 §2.1） |
| 网表/同步 | ✅ components=22 非空，原理图↔PCB 同步未回退（K3 未复发） |
| ERC | ⚠️ 117 warn / 0 fatal / 0 error；CHECKFLOATPIN 3（与上轮持平） |
| DRC | ❌ `failed/25`（69→25，清 44 项）；Common 24（No Connection）+ copperThickness 1；**无 Safe Spacing** |
| 残留 24 项 | GND 10 / +3V3 2 / MIC_WS·SD·SCK 各 2 / OLED_RST·DC 各 2 / CAM_SDA 2 / CC1 1 |
| 三件 | ✅ BOM 3016B / 网表 61958B(comp=22) / Gerber 78978B 非空（针对 PCB2 重导） |
| **可打样** | ❌ **否**。DRC≠0，如实判「可人工核对、不可打样」，不放宽断言、不硬编码 PASS |

残留根因：电源地网格（layer1 34 线 + layer2 46 线）把板子分割，MIC/OLED 信号两层均被封锁；清零需重布电源地或专业多层布线，超出"逐网布线"范围且风险高，按 §5 停止。

## 5. 新增坑（本轮 K37~K41，已反哺 skill）

- **K37** `pcb_Document.beginCommandGroup()` 须传非空 groupId 字符串，否则 `commitCommandGroup()` 报 `[INVALID_PARAM] groupId 必须是非空字符串`；但线已落盘、不影响布线结果（本轮未用命令组，直接 create）。
- **K38** `PCB_PrimitiveLine.getAll(layer)` / `PCB_PrimitiveVia.getAll(layer)` 传层参数返回 0（过滤语义坑），不带参数才返回全部（80 线 / 20 过孔）。
- **K39** 布线净空必须按层判断：顶层走线只查 layer1 线；layer2 线不构成顶层障碍；TH pad（layer12）顶/底可见。误把 layer2 当顶层障碍会导致大量网误判不可布（本轮由此从"19 可连"翻案）。
- **K40** `skill/scripts/export_fab.js` 写死 `pcbs[0]`（多 PCB 工程为 PCB1 空板），直接导出会得空板三件（网表 847B 空、Gerber 4330B）；须先 `getAllPcbsInfo()` 找目标板 PCB2 → `openDocument/activateDocument` 再导出，得网表 61958B / Gerber 78978B。
- **K41** 补料器件落位须确认在板框内：TASK-065 补的 C4/R1/R2 落在框外 y≈-8200（超长跨距 6000mil），须先移入框内再布线；可用网格搜索找安全落点（避开 pad/线/过孔、距关联 pad ~70mil）。

## 6. 收尾与红线

- 会话 destroy 复查 closed、用户会话 `4fe6fa3a` 未碰；临时诊断脚本 `_*`（约 20 个）按用户历史意愿保留现场、不入库。
- 备份：工程改前备份至 `.workbuddy/archive/TASK-066_工程备份_20261216/`（2.1M）。
- 未改权威指南；未虚勾可打样；未放宽断言；未 git 写（commit/push 按 §8 由窗口零复核报名规则后统一外发）。
- 打样前实物核对（OLED 丝印 / OV2640 脚序）与签字/下单/付款仍须用户本人。

## 7. 交下一窗口/用户

- 残留 24 项 No Connection 被电源地网格封锁，清零需重布电源地网络（把封锁的 GND/+5V/+3V3 横线让路）或专业多层布线；属下一阶段可打样前置。
- K29（headless 工程上下文未就绪）本单未占用、未处理。
- 精炼闸门⏳未触发（仍在持续反哺期）。
