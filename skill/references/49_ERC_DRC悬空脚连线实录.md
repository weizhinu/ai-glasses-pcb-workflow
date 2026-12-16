> 【权威源】本副本逐字复制自本仓库 `docs/47_ERC_DRC悬空脚连线实录.md`（TASK-064 真跑新增，源 commit=待提交）。冲突以仓库 git 历史为准；账户名已脱敏为 `<用户名>`。
> 【生成】2026-12-16 用本 Skill 真画 AI 眼镜板电源/地连线：DRC 36→0、三件重导；新增 K14~K19 与 ERC 残留如实判。

# docs/47 —— ERC/DRC 悬空脚连线与 DRC 清零实录（TASK-064）

- 生成：2026-12-16，窗口1 用本 Skill 真跑 AI 眼镜成品板 `projects/ai_glasses_mainboard/AIGlasses_v2.eprj3`。
- 会话：独立 headless `aaf2b5bb-5c07-4a5f-8424-d1681917c104`；`doctor` 全绿；未碰用户会话。
- 红线：只连有依据的电源/地网络，5 组信号脚 GPIO 未坐实不臆造；ERC/DRC 结论如实写，不硬编码 PASS；打样签字/下单/付款由用户本人完成。

## 1. 开场诊断（先查后动）

### 1.1 ERC 真实构成

激活 `Schematic2/P1`（`parentSchematicUuid=e8ce091aa9b1f7e0`）后跑 `sch_Drc.check(true,false,true)`：

```text
total=36 / 52（不同阶段复判）
byRule: SHOWDANDLING 2→1 / OBJECTOUTSIDESHEET 29→46 / CHECKFLOATPIN 5
```

结论：warn 主体是对象落在图框外，不是 fatal/error；真正电气悬空为 5 组 `CHECKFLOATPIN`，均为信号脚，docs 未坐实 GPIO 分配，不能随手连线。

### 1.2 DRC 17→36 的根因（新坑 K14）

- 首次 `pcb_Drc.checkDetailed({includeGroups:false})`：`state=failed,totalCount=17,failedItems=0`。
- 绑 19 个电源/地网标并 `importChanges(undefined,true)` 后：`totalCount=36`。
- 按 `obj1 + 坐标` 集合比对：相同 17 项、新增 19 项、移除 1 个空对象。新增 19 项逐项回读均为刚绑定的电源/地焊盘：J1 4、U2 2、U5 4、C3 2、MK1 4、TP3 1、J2 2。
- 结论：**不是重复导入或同步失败**，而是 PCB 之前不知道这些焊盘同网，导入后真实暴露为“未布线”；应进入布线，不应回退网标或用断言掩盖。

### 1.3 网表与器件身份

`SCH_Netlist.getNetlist('JLCEDA')` 结构：`components` 是对象字典；`pinInfoMap` 给 `name/number/net`。初始仅 11 脚有网标，网络 GND/+3V3/+5V/EN；器件 19 个。器件身份由 `Manufacturer Part` 坐实：U1=ESP32-S3-WROOM-1-N8R8、U2=CH340C、U3=TP4056、U4=DW01、U5=AMS1117-3.3、J1=Type-C-16P、J2=OV2640、MK1=INMP441、LCD1=OLED-6PIN。

## 2. 有依据的网标绑定

用 `sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName:'Schematic2',pageName:'P1',net,x,y})` 绑精确引脚坐标，不猜测：

- 去耦电容地端：C1/C2/C3 pin2 → GND（3）。
- 器件电源/地：U2 pin1 GND / pin16 VCC→+5V；U5 pin1 ADJ(GND)→GND、pin2 VOUT→+3V3、pin3 VIN→+5V、pin4 VOUT→+3V3；J1 A1B12/B1A12→GND、A4B9/B4A9→+5V；J2 pin1→+3V3、pin18→GND；MK1 pin5/6/9→GND、pin7 VDD→+3V3（16）。
- 合计 19 个网标，`errors=[]`；复判网络计数 GND 15、+3V3 7、EN 1、+5V 5。
- 未连：U1 IO、J2 摄像头信号、J3/MK1 等信号脚；原因：引脚矩阵/拓扑未坐实，不能编造 GPIO。

## 3. PCB 布线真跑（DRC 36 → 0）

### 3.1 API 实查

先查签名再调用：`pcb_PrimitiveLine.create(net,layer,x1,y1,x2,y2,width,lock)`、`pcb_PrimitiveVia.create(net,x,y,holeDiameter,diameter,...)`、`pcb_PrimitivePour.create(net,layer,complexPolygon,...)`、`pcb_PrimitivePolyline.create(net,layer,polygon,...)`、`pcb_PrimitiveLine.delete(ids)`、`pcb_Drc.checkDetailed()`。

### 3.2 覆铜 API 边界（新坑 K15）

创建板框 `['R',-180,-4000,4560,3950,0,0]`（layer 11）成功；创建顶层/底层 GND 覆铜边框成功，但 `rebuildAllCopperRegions()` 返回 `count=0`，逐边框 `rebuildCopperRegion()` 也无填充。API 文档已注明当前版本在纯 API 创建的覆铜上重建可能内部报错。**结论：本环境不能靠 API 覆铜把 DRC 清零，改用显式走线+过孔。**

### 3.3 显式布线与迭代

- 顶层 +5V/+3V3 走线，底层 GND 主干；GND 顶层 SMD 焊盘先经 12/24mil 过孔下地，再通过底层线连成网。
- 全部违规格子最终都是电源/地；没有为消除 DRC 而接任何信号 GPIO。
- 迭代实测：

| 阶段 | DRC totalCount | 主要问题 |
|---|---:|---|
| 同步后 | 36 | 全 No Connection（17 旧 + 19 新） |
| 首轮走线 | 33 | Via Size 21 + Safe Spacing 12，No Connection 已 0 |
| 修孔径 | 24 | 孔径全部改 12/24mil 后 Via Size 清零 |
| 逐条避让 | 12→9→7→2→0 | U3/U1/D1/MK1/J2/C3 周边安全间距，逐一改道 |

### 3.4 新坑

- **K16 孔径硬指标**：DRC 规则 `JLCPCB Capability(Two Layers Board)` 实测 `viaOuterdiameterMin≈0.5mm`、`viaInnerdiameterMin≈0.3mm`；最初 10mil 孔不合规，统一改 12mil 孔 / 24mil 外径后清零。
- **K17 删除/分割坑**：`pcb_PrimitiveLine.delete([...])` 批量删除遇到过期/被分割 ID 会整体失败并留下旧线；必须逐条删，按 `getAll()` 的端点坐标复查，不能只看调用返回。原生还会把交叉后的长线分割成新 ID，旧 ID 清单不可信。
- **K18 安全间距绕障**：用 `getState_Pad()` 读实际焊盘尺寸，不只看中心点。U3 无网络脚列、U1 的 EN/IO 列、D1 焊盘、MK1 密集脚、J2 长焊盘、C3 地脚都曾触发 Safe Spacing；最终用 y 干线抬高/下移、x 走线避让、顶层/底层换层解决，未放宽规则。
- **K19 覆铜不可用时的兜底**：显式线+过孔可把 DRC 清零，但需要多轮“违规对象→对象 ID→坐标/网络→改道→复判”；每轮都要回读业务结果，不能因 `ok:true` 就宣布完成。

## 4. 最终验收（真实返回）

```text
ERC strict : total=52, byRule={SHOWDANDLING:1, OBJECTOUTSIDESHEET:46, CHECKFLOATPIN:5}
DRC        : state=passed, totalCount=0, failedItems=0
NETLIST    : components=19, nets={GND:15, +3V3:7, EN:1, +5V:5}
PCB        : components=19, pads=166, lines=80, vias=20
三件导出   : BOM 2786B / 网表 53215B / Gerber.zip 77306B，全部非空
```

判定：制造规则层面 DRC=0、网表非空且同步、三件齐；但 ERC 仍有 5 组信号脚悬空与 46 项图框外对象，信号 GPIO 未在 docs 坐实，且打样前人工签字/下单/付款必须由用户本人完成。**结论：可人工核对，不判“最终功能板已可打样”。**

## 5. 待用户/后续窗口

- 若进入最终打样：先补信号脚 GPIO 分配依据（docs/26/官方册/用户拍板），再消 5 组 CHECKFLOATPIN；图框外对象需人工核对/整理布局。
- 本实录为 §13 反哺权威源；内嵌副本见 `skill/references/49_ERC_DRC悬空脚连线实录.md`。
