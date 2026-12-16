> 【权威源】本文件逐字复制自本仓库 docs/59_四层板与缩板框CLI能力spike实录.md（四层板与缩板框 CLI 能力 spike 实录，工程副本 `projects/_spike_4layer/` 实测，原工程零改动）。在仓库内可按路径核对原文；脱离本包亦可独立使用。
> 【生成】2026-12-16 15:1x 用户「先接着做板子、按收缩到 10×10」拍板后的 spike 实录（改层数 4=GO、缩板框 3900×3900=GO、内层走线/覆铜可用、K52~K54）；本副本于 v2.7.0 补入 skill 包；账户名已脱敏为 <用户名>。

# docs/59 四层板与缩板框 CLI 能力 spike 实录

> 本文为仓库 docs/59 权威实录。目标：验证嘉立创 EDA CLI 4.1.128 能否落地「缩板框到 ≤10×10cm + 4 层板」方案（用户 2026-12-16 15:1x 拍板「先接着做板子，按照收缩到10×10」）。
> 本单只在**工程副本** `projects/_spike_4layer/` 实测，原工程 `projects/ai_glasses_mainboard/` 零改动；全程 headless 自建会话、用户会话未碰；临时件 `_spike_*` 不入库。

## 0. 结论（go/no-go）

**GO — 4 层板 + 缩板框在 CLI 下可落地。** 三项核心能力全部实证：
1. ✅ 改层数：`pcb_Layer.setTheNumberOfCopperLayers(4)` 返回 `true`，磁盘层配置 Inner1(15)/Inner2(16) 的 `use` 由 `false`→`true`（仅这两层启用 = 真 4 层）。
2. ✅ 缩板框：板框是 `pcb_PrimitivePolyline`（layer 11，id `803f29acf32492f6`），`polyline.modify(id,{polygon:新多边形})` 把 `["R",-180,-4000,4560,3950,0,0]` 改为 `["R",-180,-4000,3900,3900,0,0"]`（=99.06×99.06mm，卡进 ≤10×10cm），回读一致、save 落盘实证（mtime 更新、磁盘 grep 到新 path）。
3. ✅ 内层可用：内层 GND 覆铜 `pcb_PrimitivePour.create('GND',15,...)` 成功返回 id；内层走线 `pcb_PrimitiveLine.create('GND',15,...)` 成功、layer=15；DRC 未报「非法层」。

**保留风险**：`pcb_Layer.getStackup()` 改层后仍只列 TOP/BOTTOM 两层铜（未含内层），与磁盘层配置矛盾——以磁盘 `use` 标志为准判 4 层生效，但正式做工须再导出 Gerber 核对是否含 Inner1/Inner2 层文件（`getGerberFile` 返回对象用 `sys_FileSystem.saveFile` 导出，不是 `saveFileToFileSystem`——后者报 Blob 类型错误）。

## 1. API 能力清单（现场 `doc api` 实查，非编造）

| 能力 | API | 签名/结果 |
|---|---|---|
| 改层数 | `pcb_Layer.setTheNumberOfCopperLayers` | beta；参数 `numberOfLayers: 2\|4\|6...`；返回 boolean；备注「内层上有图元时无法减少层数」 |
| 读层 | `pcb_Layer.getAllLayers` | 返回全部层（含 32 个 SIGNAL 内层，id15~46；`getAllLayers` 是**最大能力列表**，非实际启用层数，须看 `use` 字段） |
| 读叠层 | `pcb_Layer.getStackup` | 返回 IPCB_Stackup {layers,totalThickness,unit}；**实测列 TOP/BOTTOM 两层铜，未含内层**（见保留风险） |
| 板框图元 | `pcb_PrimitivePolyline` | getAll/find layer 11 → id；`getState_Polygon`/`setState_Polygon`；`modify(id,{polygon})` |
| 覆铜 | `pcb_PrimitivePour` | create(net,layer,complexPolygon,...)、modify、getAll、getState_ComplexPolygon；`rebuildAllCopperRegions()` 返回 `[]`（K15 老坑重现：纯 API 覆铜不填充） |
| 覆铜单框重建 | `pour.rebuildCopperRegion()` | 可对单个 pour 实例调用，返回 Promise；效果待正式做工核验 |
| 批量扇出 | `pcb_Document.fanout(options)` | beta；options 含 componentIds/fanoutType/viaPadSpacing 等；返回 {accepted,jobId} |
| 自动布线 | `pcb_Document.autoRouting` / `startAutoRouting` | 已有实证：TASK-066 三次全 0/N 失败，不能依赖 |
| 导出 Gerber | `pcb_ManufactureData.getGerberFile` | 返回 Gerber 对象；存盘用 `eda.sys_FileSystem.saveFile(file,'name.zip')` |

## 2. 实证过程与关键数据

### 2.1 spike1（改层数 + 建内层覆铜）
- `projectReady` true（绝对路径，1 次就绪）；PCB 列表 PCB1/PCB2；打开 PCB2 tab docReady true。
- 改层前：SIGNAL 计数 34（含 32 个未启用内层）、GND 覆铜 2 个（layer1 GND_TOP / layer2 GND_BOTTOM，polygon 均 `["R",-160,-3980,4520,3910,0,0]`）。
- `setTheNumberOfCopperLayers(4)` → `true`；getAllLayers 出现 Inner1(id15)/Inner2(id16)。
- 新建 layer15 GND 覆铜 → id `97d6bd7cea2016b0`，layer=15 ✅。
- `rebuildAllCopperRegions()` → `[]`（K15 重现）。

### 2.2 spike2（叠层 + 板框 + 内层重建 + DRC）
- `getStackup().layers` 中 kind=copper 的只有 Top(id1,thick1.379)/Bottom(id2,thick1.378)——**未含内层**（矛盾点）。
- 三个 pour：GND_TOP(l1)、GND_BOTTOM(l2)、SPIKE_INNER_GND(l15)，polygon 均为复杂多边形对象 `{polygon:[...]}`。
- 板框 POUR 查找失败（`boardPour.found=false`）——因板框不是 POUR 而是 POLY。
- 内层 pour 单框 `rebuildCopperRegion()` → Promise（效果未量化）。
- DRC 改层+建内层覆铜后仍 `failed/69`（布线未动，符合预期）。

### 2.3 spike3（缩板框实测）
- 定位板框：`pcb_PrimitivePolyline.getAll()` → 1 条，layer=11，id `803f29acf32492f6`。
- 原 polygon `{polygon:["R",-180,-4000,4560,3950,0,0]}`。
- `pcb_MathPolygon.createPolygon(['R',-180,-4000,3900,3900,0,0])` → 新 polygon。
- `pcb_PrimitivePolyline.modify(id,{polygon:新})` → 返回对象 polygon 已更新；`get(id).getState_Polygon()` 回读一致 ✅。
- save → true；磁盘 PCB2.epcb2 grep 到 `"path":["R",-180,-4000,3900,3900`，mtime 更新 ✅。

### 2.4 spike4（内层走线 + DRC + 落盘）
- `pcb_PrimitiveLine.create('GND',15,-100,-3900,100,-3900,10,false)` → id `22fcd6224ade9aff`，layer=15 ✅；DRC 未报非法层。
- DRC `failed/71`（较 69 +2，因缩板框与内层测试线引入新间距；real work 须靠重布局消化）。
- save true、落盘实证。

### 2.5 层数磁盘实证（go 判据）
对比备份（原2层）与 spike（改4层）的 PCB2.epcb2 层配置：
| 层 | 备份 use | spike use |
|---|---|---|
| 1 TOP | true | true |
| 2 BOTTOM | true | true |
| 15 Inner1 | **false** | **true** |
| 16 Inner2 | **false** | **true** |
| 17 Inner3 | false | false |
→ 确认只启用 Inner1/Inner2 两层 = 真 4 层，`setTheNumberOfCopperLayers(4)` 落盘生效。

## 3. 新坑（待反哺 skill）

- **K52（相对路径 open 致工程树 pending）**：`lceda-pro open --path projects/xxx/AIGlasses_v2.eprj3 --headless true` 用**相对路径**时，`dmt_Project.waitForReady` 12 次（每次 20s）仍 false、`getCurrentProjectInfo`/`getAllPcbsInfo`/`getAllSchematicPagesInfo` 全部 await 永远 pending（无返回也无异常，字段根本不设）——不是「返回空」而是「卡住」。改用**绝对路径** `D:/.../projects/xxx/...eprj3` 重开后，1 次 waitForReady 即 true、PCB 列表正常。**规约：open 一律绝对路径**。`session list` 里相对路径会话 path 显示为相对路径、status alive 但工程树不可用，是识别特征。
- **K53（getStackup 与磁盘层配置矛盾）**：`setTheNumberOfCopperLayers(4)` 后磁盘层 `use:true` 已启内层，但 `getStackup()` 仍只列 TOP/BOTTOM。判层数以磁盘层配置（或 getAllLayers 的 `use` 字段）为准，不轻信 getStackup。
- **K54（getGerberFile 导出存盘 API）**：`getGerberFile` 返回对象用 `sys_FileSystem.saveFile(file,'name.zip')` 存盘；用 `saveFileToFileSystem` 报 `TypeError: Failed to execute 'readAsDataURL' on 'FileReader': parameter 1 is not of type 'Blob'`。
- **K15 重现**：`rebuildAllCopperRegions()` 仍返回 `[]`，纯 API 覆铜不填充，正式做板不能靠它清零 DRC。

## 4. 下一步（TASK-074 待建）

1. 在原工程副本备份上：改层数 4 → 缩板框 3900×3900 → 按功能分区重排 22 器件（全入新框）→ 删顶层两条电源横线、电源改 Inner2 平面 → 并口 dog-bone 扇出走 Inner1/底层 → 分段跑 DRC。
2. 导出 Gerber 核对含 Inner1/Inner2 层文件（验证 K53 矛盾不影响制造）。
3. ERC43 按 docs/48+49 三分类坐实；三件重导；六判据复验如实判。
4. 遇坑按 §13 六步反哺 skill（本单 K52~K54 + 已验证能力清单）。

> 本单未建新正式单、未改原工程、未 git 写、未外发、未代本人下单；spike 副本 `_spike_4layer/` 与临时脚本 `_spike*` 保留现场、不入库。
