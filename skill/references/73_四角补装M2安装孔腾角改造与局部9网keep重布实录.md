> 【权威源】本文件逐字复制自本仓库 docs/70_四角补装M2安装孔腾角改造与局部9网keep重布实录.md（四角补装 M2 安装孔 + 腾角改造 + 局部 9 网 keep 重布实录）。在仓库内可按路径核对原文；脱离本包亦可独立使用。
> 【生成】2026-12-17 23:5x–2026-12-18 05:0x 窗口1执行 TASK-084（用户「按四角各补 1 个，别只留 H1」→ 四角被器件/走线占满 → 用户拍板腾角改造）：v13 仅 H1(370,135) → LCD1→(1920,1800)、J4→(1935,185,90°) 腾角 + Schematic2 加 H2(370,1765)/H3(2350,150)/H4(2360,1790) 同料号单脚悬空 → 删受影响 9 网全部铜（100 线 11 孔，822→722 线、78→67 孔）→ 官方 startAutoRouting keep + RoutingNets 9 网（autoroute-1，约 50 秒 completed）→ 新会话 DRC passed/0 → 51 器件/262 焊盘/841 线/78 孔/2 覆铜 → 三件 + 网表文件3.tel 重导 → 同步仓库；新坑 K106（已布板补孔须腾角改造、删受影响网全部铜、多网 keep 重布可通、同会话 842 vs 新会话 841）；账户名已脱敏为 <用户名>。

# 70 · 四角补装 M2 安装孔 + 腾角改造 + 局部 9 网 keep 重布实录（TASK-084 / K106）

> 时间：2026-12-17 23:5x–2026-12-18 05:0x（窗口1，TASK-084）
> 触发：用户「我那个图纸怎么只有一个螺丝呀，有没有什么问题啊？」→ 实地核 v13 五处仅 H1 → 用户「补吧，按四角各补 1 个，别只留 H1」→ 四角被器件/走线占满 → 用户拍板选「腾角改造（推荐）」
> 交付：`AIGlasses_v14` 工作副本（`C:/Users/<用户名>/Documents/LCEDA-Pro/projects/AIGlasses_v14/`）→ 已同步仓库 `projects/ai_glasses_mainboard/`；commit 见仓库 `git log`（本单第 79 条）；工作区 `D:/项目开发/AI画PCB/网表文件3.tel`（Protel2）。
> 本篇重点 = 本轮新坑 **K106**：在已布线整板上补安装孔不能四角硬塞——先净空扫描 → 挪开挡位器件 → **删受影响网络全部铜**（不只 DRC 冲突段）→ 归零 Safe Spacing 后用 `startAutoRouting` `keep` + `RoutingNets` **多网清单（9 网）**局部重布可 `completed` 且真布通（对照 K105 单网 0 线）；同会话线数读数（842）与新会话落盘数（841）仍差 1 段，以新会话为准。

## 一、v13 安装孔现状核查（五处仅 H1）

- 原理图2（Schematic2）/ PCB2 / BOM / 网表 / Gerber 钻孔五处一致：**仅 H1 一个安装孔**，不是导出遗漏。
- H1：`C9900004684` / 名称「M2铜柱」/ 封装 `TH_BD4.0-D2.0`（footprint uuid `a97dc22ba2dcb574`）/ 单脚（pin 1）悬空不接网 / PTH 钻孔 2.5mm、焊盘 4.5mm（177.2mil）/ 位置 **(370,135)mil（左下角）**。
- 结论：v13 全板重排时只放了 H1，H2~H4 缺失。

## 二、四角被占满与腾角改造

### 2.1 净空扫描

- 写 `_v14/analyze_holes.py`、`best_holes.py`：从 v13 工程 `.epcb2` 解析器件实体 bbox + 走线/过孔/焊盘几何，按 5mil 网格扫安装孔安全落点（距板边≥1mm、距所有焊盘/过孔/走线≥6mil、不进天线净空 x820~1600·y1862~1900、不压器件实体）。
- 结果：全板仅 1541 个可行点且绝大多数落在底边 y≈100~180 窄带；四角（约 (370,1765)/(2130,1765)/(2130,135)）全部压器件/走线——右上被 LCD1 (2080,1800) 占、右下被 J4 (2280,240) 焊盘占、左上走线密集。**不挪件四角无安全落点**，故向用户给出「腾角改造（推荐）」并获拍板。

### 2.2 腾角方案与落点

| 器件/孔 | 改前 | 改后 | 说明 |
|---|---|---|---|
| H1 | (370,135) | **不动** | 左下角 |
| H2 | —（新增） | **(370,1765)** | 左上角 |
| H3 | —（新增） | **(2350,150)** | 右下角（初放 (2130,135) 后东移修正） |
| H4 | —（新增） | **(2360,1790)** | 右上角 |
| LCD1 | (2080,1800) | **(1920,1800)** | 左移 160mil 腾右上角 |
| J4 | (2280,240) | **(1935,185) rot=90°** | 旋转 90° 移到底边中部腾右下角 |

- H2~H4 在 Schematic2 添加：`sch_SourcePrimitiveComponent.add({...ID, libraryUuid, name:'M2铜柱', x, y, designator})` ×3 → `sch_Document.save()` + `waitForPersistReady` → `pcb_Document.importChanges(undefined,true)` 同步 PCB；与 H1 同料号同封装、单脚悬空。
- 首次摆位（`move2.js`：LCD1→(1920,1800)、J4→(1750,170,90)、H2→(370,1765)、H3→(2130,135)、H4→(2360,1790)）后 rebuild + save：**DRC failed 56（Safe Spacing 41 + No Connection 15）**，822 线 / 78 孔 / 2 覆铜。

## 三、删受影响网络全部铜 + 本地 9 网 keep 重布

1. **按 DRC 违规对象反查受影响网络 9 个**：`+3V3`、`BAT_NEG`、`BAT_RAW`、`CAM_HREF`、`CAM_SCL`、`CAM_SDA`、`GND`、`OLED_DC`、`OLED_RST`。
2. `del.js` 删除这 9 网**全部**走线与过孔（不只冲突段）：删 **100 线 + 11 孔** → **722 线 / 67 孔** → DRC failed 29（Safe Spacing 1 + No Connection 28）。
3. **修正落点**（`mvj4.js` / `mvj4b.js`）：J4 (1750,170,90)→(1935,185,90)、H3 (2130,135)→(2350,150) → DRC failed 28，**全部 No Connection、Safe Spacing 0**。
4. `start_ar.js` 调官方引擎局部重布：
   `startAutoRouting({ RoutingNets:['+3V3','BAT_NEG','BAT_RAW','CAM_HREF','CAM_SCL','CAM_SDA','GND','OLED_DC','OLED_RST'], cornerStyle:0, existingPrimitiveMode:'keep', optimization:1, layers:[1,2] })` → 作业 `autoroute-1`；`poll_ar.js` 轮询 `getAutoJobStatus('autoroute-1')`：progress **49 → completed 100**（约 50 秒）。
5. 回读：同会话 `check_after.js` **842 线 / 78 孔 / 2 覆铜 / DRC passed 0**；关会话重开**新会话** `verify_v14.js`：**51 器件 / 262 焊盘 / 841 线 / 78 孔 / 2 覆铜 / DRC passed 0**（差 1 段，见 K106④）。

## 四、K106 新坑：已布板补孔/挪件改造的局部重布口径

### 现象与证据

| 证据（`_v14/`） | 内容 |
|---|---|
| `allcomps.out.json` + `analyze_holes.py` / `best_holes.py` | v13 仅 H1 一个安装孔；5mil 扫描 1541 可行点多在底边 y≈100~180，四角全被器件/走线占 |
| `add_holes.js`（Schematic2 加 H2~H4）+ `sync_pcb.js` | 原理图加 3 个 M2铜柱、悬空 → `importChanges(undefined,true)` → PCB 51 器件 |
| `move2.out.json` | 挪 LCD1/J4/H2/H3/H4 后：DRC failed **56**（Safe Spacing 41 + No Connection 15），822 线 / 78 孔 / 2 覆铜 |
| `delids.json` / `del.out.json` | 删 9 网全部铜：`delL:true delV:true`，**722 线 / 67 孔**（−100 线 −11 孔），DRC failed **29**（Safe Spacing 1 + NC 28） |
| `mvj4b.out.json` | J4→(1935,185,90)、H3→(2350,150)：DRC failed **28，全 No Connection、0 Safe Spacing** |
| `start_ar.out.json` / `poll1/2.out.json` | `jobId: autoroute-1` → progress 49 → `completed` 100 |
| `after_ar.out.json`（同会话） | 842 线 / 78 孔 / 2 覆铜 / DRC passed 0 |
| `verify_v14.out.json`（新会话） | **51 器件（含 H1~H4）/ 262 焊盘 / 841 线 / 78 孔 / 2 覆铜 / DRC passed 0** |
| `erc_all.out.json` / `erc_warn.json` | Schematic1 0 条；Schematic2 **263** 条 = OBJECTOUTSIDESHEET 261 + ATTRMATCHCODE 1 + CHECKFLOATPIN 1 组 3 脚（H2.1/H3.1/H4.1 悬空），**0 error 全非电气** |
| `exports_v14/` + `export_final.json` | BOM.xlsx 9455B / Netlist.net 119951B / Gerber.zip 177903B / 网表文件3.tel 54757B |

### 现象要点

1. 四角直接补孔不可行：不挪件无安全落点，硬塞必报 Safe Spacing/No Connection。
2. 挪件后 DRC 56；只删冲突直接相关的线不够——须先删受影响 **9 网全部铜**（100 线 11 孔）再重布。
3. `startAutoRouting` `keep` + `RoutingNets` **多网列表（9 网）**返回 completed 且**真布通**（新会话 841 线、DRC passed/0），与 K105 单网 `RoutingNets:['SPK_SD']` 返回 completed 却 0 线形成对照。
4. 同会话回读 842 线 vs 新会话 841 线（K89 复现）：落盘/判决以**新会话**为准。
5. `sch_Drc.check(true,false,true)` 必须逐页 `openDocument` + `activateDocument` + `waitForDocumentReady` 后调用；只激活一页时另页报 `doctype(3) not support check sch drc`。

### 结论（根因）

- 在已布线板上加机械孔 = 改布局：孔位 → 器件让位 → 受影响网络旧铜作废 → 局部重布。跳过任何一步都会残留 Safe Spacing 或 No Connection。
- 单网 keep 局部重布存在 0 线（K105）；多网清单（本次 9 网含两电源网/GND + 相机与 OLED 控制网）时引擎按完整子集求解，能完成并布通。

### 修法 / 防复发（可勾选动作，已写入 SKILL 门禁 26、台账与 52 速查）

1. 补孔/加件前先做全板安全落点扫描（板边/天线净空/焊盘/过孔/走线/器件实体）；四角无净空就走「腾角改造」路线并让用户拍板，不硬塞。
2. 挪件（`pcb_PrimitiveComponent.modify(id,{x,y,rotation})`）后先 save + rebuild 查 DRC；**只有 No Connection、Safe Spacing=0** 才进重布，否则先修落点。
3. 重布前按 DRC 违规对象反查受影响网络清单，**删除这些网络全部线+过孔**（不只冲突段），再 `startAutoRouting({cornerStyle:0, existingPrimitiveMode:'keep', optimization:1, layers:[1,2], RoutingNets:[...受影响网络]})` → 轮询 `getAutoJobStatus('autoroute-1')` 到 `completed`。
4. 完成后回读：受影响网络是否都恢复 + 全网线段/过孔/器件/焊盘/覆铜计数 + `pcb_Document.save()` → **关会话重开新会话**复核 DRC `passed/0`（以新会话计数为准；本单同会话 842 vs 新会话 841）。
5. 原理图加单脚悬空安装孔：`sch_SourcePrimitiveComponent.add` ×N → `sch_Document.save()` + `waitForPersistReady` → `pcb_Document.importChanges(undefined,true)`；ERC 逐页激活后再 `sch_Drc.check`，CHECKFLOATPIN 1 组 3 脚 = H2~H4 悬空属非电气警告。

## 五、终验（TASK-084 收口数据）

| 项 | 实测 |
|---|---|
| 层数/板框 | 2 层；2500×1900mil（63.5×48.26mm） |
| 器件/焊盘 | **51 器件**（48 原件 + H2/H3/H4）/ **262 焊盘**（259 + 3） |
| 安装孔 | H1(370,135) 左下、H2(370,1765) 左上、H3(2350,150) 右下、H4(2360,1790) 右上；均 `C9900004684` / `TH_BD4.0-D2.0` / 单脚悬空 |
| 挪位器件 | LCD1 (1920,1800)、J4 (1935,185) rot=90° |
| 走线/过孔 | **841 线 / 78 孔**（重布 9 网：删 100 线 11 孔 → 722 线 67 孔 → completed → 新会话 841 线 78 孔） |
| 覆铜 | 2 块 GND |
| DRC（新会话复核） | **passed / 0** |
| ERC | Schematic1 **0**；Schematic2 **263 warn**（OBJECTOUTSIDESHEET 261 / ATTRMATCHCODE 1 / CHECKFLOATPIN 1 组 3 脚），**0 error，全非电气** |
| 网表 | 51 器件 / 56 网；H1~H4 均单脚悬空不在任何网络 |
| 导出（`_v14/exports_v14/` → 仓库 `exports/`） | `BOM.xlsx` 9455B、`Netlist.net` 119951B、`Gerber.zip` 177903B（15 条目无 InnerLayer、GKO 63.5×48.26mm）、`网表文件3.tel` 54757B（Protel2，51 器件 56 网） |
| Gerber PTH 2.5mm 钻孔 | **4 个**：(9.398,3.429)、(9.398,44.831)、(59.69,3.81)、(59.944,45.466)mm |
| 同步 | 仓库 `projects/ai_glasses_mainboard/` 逐文件 md5 一致（BOM `fd27cb7a…`、Netlist `41e01744…`、Gerber `3b5ffb1b…`、网表文件3 `f6db0959…`）；v13 原样存档未动 |

## 六、残留（如实列）

- H2~H4 按实测净空就近落位，**非严格镜像对称**（H3 x2350 vs H1 镜像位 2130；H4 (2360,1790) vs 镜像位 (2130,1765)），系避让 J4 让位后焊盘与 LCD1 缩进所致；不阻断打样。
- H2~H4 在 Schematic2 为单脚悬空，ERC 报 CHECKFLOATPIN 1 组 3 脚（非电气）；BOM 多 3 行 M2铜柱。
- 改造动了 LCD1/J4 位置并重布 9 网（总线段 823→841、孔 78 不变、器件 48→51、焊盘 259→262），非「只加孔不动布线」；如需严格对称/零挪件须另开单重排。
- 打样下单/付款/签字/实物核对须用户本人；v13 备份未动。
