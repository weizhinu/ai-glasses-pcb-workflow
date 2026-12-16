> 【权威源】本文件逐字复制自本仓库 docs/60_原理图ERC悬空清零实录.md（TASK-074 原理图 ERC 悬空清零真跑实录）。在仓库内可按路径核对原文；脱离本包亦可独立使用。
> 【生成】2026-12-16 用户拍板「ERC 清零·诚实标注」后，执行窗口 43 脚分治（6 真接线 + 37 标 NC + 4 注释）+ 双链路落盘 + 重开会话复核实录；账户名已脱敏为 <用户名>。

# docs/60 原理图 ERC 悬空清零实录（TASK-074 原理图坐实 · 2026-12-16 15:3x）

> 权威源：本文件。skill 内嵌副本见 `skill/references/62_原理图ERC悬空清零实录.md`（逐字一致 + 权威源锚点）。
> 目标板：`projects/ai_glasses_mainboard/AIGlasses_v2.eprj3` / 原理图 Schematic2·P1。
> 会话：独立 headless（2347335c→重开 b358d07c 复核）；doctor 全绿；用户会话 aa99b37f（alive）未碰，收尾 destroy 复查 closed。
> 口径：**ERC 清零·诚实标注**——有依据的信号真接线，占位/预留脚标 NC+注释，不臆造充电回路（用户 2026-12-16 15:2x 拍板）。

## 1. 任务前提与基线

用户「先把原理图画好」。基线：TASK-065 已绑 54 网标（信号网 28→91）、TASK-070 已把 A 类 28 脚标 NC（ERC 72→43）。剩 **43 脚悬空 = ERC `byRule[CHECKFLOATPIN]` 2 组（30+13）**，是本轮"原理图没画好"的真实清单。按 K51 展开 `primitives[]` 拿全脚位，不拿组数当脚数。

## 2. 43 脚逐脚分类（不臆造，docs/48+49+01 为依据）

用 `sch_SourcePrimitiveComponent.get({projectId,designator})` 拿每脚 `pinNumber/pinName/x/y/primitiveId`（K30：U1 符号 pinNumber≠GPIO 名，按 pinName 动态定位），网表 `pinInfoMap{}` 查当前 net。43 脚分四类：

| 类别 | 脚位 | 处置 | 依据 |
|---|---|---|---|
| ① 真信号·有依据 | U2.5(D+)/U2.6(D−)、J1.A6/B6(DP1/DP2)、J1.A7/B7(DN1/DN2) | **绑网标真接线**：USB_DP=U2.5+A6+B6、USB_DN=U2.6+A7+B7 | docs/48 §5.4 USB-UART 桥接；Type-C 正反插两对 DP/DN 都要接同一网 |
| ② 占位芯片·外围件缺失 | U3 TP4056 全 9 脚（TEMP/PROG/GND/VCC/BAT/STDBY/CHRG/CE/EP）、U4 DW01 全 6 脚（OD/CSI/OC/TD/VDD/VSS） | **标 NC + 注释**「第4周扩展占位，外围件 8205A/PROG/电池座未设计，不臆造充电回路」 | docs/01「锂电充电=第4周扩展·未做」；BOM 无充电外围件 |
| ③ 预留件·无用途 | J3 全 16 脚（2x8 扩展排针）、J1 机械脚 1/2/3/4（屏蔽固定脚非信号） | **标 NC + 注释**「预留/固定脚，打样前按实物核对」 | docs/48 §6、docs/49 已判 D1 同类不臆造 |
| ④ 退耦电容另一端 | C1.2 / C2.2（100nF，pin1 已接 GND） | **标 NC + 注释**「电源域随充电链路未定，补建电源时再定 +3V3/+5V」 | 无确证电源域，留空+注释优于臆造 |

## 3. 执行实证（CLI + 磁盘双证据）

脚本 `_sch_fix43.js`，用 Write 工具直接写（K36 禁 shell 生成含引号 JS）：

- **接线**：`sch_SourcePrimitiveAttribute.addNetLabel({projectId,schematicName:'Schematic2',pageName:'P1',net,x,y})` 6 脚全部 `ok:true`（锚点用 §2 实测坐标）。
- **标 NC**：`sch_SourcePin.setNoConnect({...,primitiveId,pinId,noConnect:true})` 37 脚全部 `applied`、failed 空。
- **注释**：`sch_SourcePrimitiveText.add({...,text,x,y})` 4 条全部 `ok:true`。
- **双 wait 落盘**（K50）：`waitForAllDocsConsistent` ok + `waitForPersistReady` ok。
- **磁盘落盘**：`Schematic2/P1.esch2` 1036587→**1057440B**（+20853B）。
- **重开会话复核**（K46/K50）：关会话后重开全新 headless `b358d07c`，ERC `byRule={SHOWDANDLING:1,OBJECTOUTSIDESHEET:118,ATTRMATCHCODE:1}`——**CHECKFLOATPIN 已消失、悬空清零**；剩余 120 warn 全是图框外对象(118)+悬浮手柄(1)+属性匹配码(1)，非电气错误。

## 4. 网表复核（无臆造网络）

重开会话导内存网表解析：`components=22, total pins=163, connected 91→97（+6 正好接线脚）, empty 66`。
- `USB_DP = [U2.5, J1.B6, J1.A6]`、`USB_DN = [U2.6, J1.B7, J1.A7]`——正反插两对都成对坐实，无孤立网。
- 66 个空 net 脚全部是有意 NC 占位（U1 禁用 IO/U2 MODEM/U3/U4 扩展/J3 排针/D1/H1/SBU），与 ERC 悬空=0 一致（网表空 net≠ERC 悬空，因为已标 NC）。

## 5. 原理图→PCB 同步（如实记 DRC 变化）

`pcb_Document.importChanges(undefined,true)` 返回 true，PCB 落盘 `PCB2.epcb2` mtime 更新（837505B）。DRC **69→75**（+6，正是新增 USB_DP/USB_DN 两条网各 3 脚的 No Connection）——布线层显性化、符合预期，如实记不放宽。当前 PCB 仍不可打样（既有卡点：2 层板 DRC 清零不可达，4 层板/重排 U1 方案待办），但**本轮只做原理图坐实，不动 PCB 布局/层数/布线**。

## 6. 最终判定（诚实分级）

| 层 | 结论 |
|---|---|
| ERC CHECKFLOATPIN | ✅ **清零**（43→0，重开会话复核持久） |
| 43 脚坐实 | ✅ 6 真接线 + 37 标 NC + 4 注释，全有据不臆造 |
| 网表 | ✅ USB D± 成对坐实、connected 91→97、无孤立网 |
| 三分类诚实性 | ✅ U3/U4 充电链路如实标占位未设计、不臆造；J3/D1/C1C2 预留标 NC+注释 |
| 可打样 | ❌ **否**。ERC 悬空已清，但 DRC 75 + 缺内层/布局卡点仍在；如实判「可人工核对·不可打样」，不放宽断言 |
| 范围红线 | ✅ 本轮只动原理图+同步 PCB 网表，未改层数/布局/布线、未 git 写、未改权威指南 |

## 7. 收尾与红线

- 自建 headless 2347335c/b358d07c 全 close+destroy 复查 closed；用户会话 aa99b37f 未碰。
- 改前完整备份 `.workbuddy/archive/TASK-074_sch_fix43_备份_20261216_153747/`（sch+pcb+eprj3，md5 一致）。
- 未虚勾可打样；未放宽断言；未 git 写（commit/push 按 §8 由窗口零复核后统一外发）。
- 打样签字/下单/付款、OLED/OV2640 实物核对、充电链路是否补建仍须用户本人。

## 8. 本轮反哺（§13 六步）

- 权威源：本文件 `docs/60`。
- 内嵌副本：`skill/references/62_原理图ERC悬空清零实录.md`（逐字一致 + 权威源锚点）。
- SKILL.md：开场门禁加第16条（ERC 悬空清零三分类+同步 DRC 显性化）、证据链/参考文件加 62 指针，版本 2.5.0→**2.6.0**。
- 来源清单：`references/00_来源与版本清单.md` 加第十七节。
- 防复发台账：K55~K57 提炼成可勾选动作写入 `中控/错误复盘与防复发台账.md` + references/52 速查。
- 闸门复验：引用计数、脚本语法、脱敏零残留（见当轮工作日志）。

> 新增坑：**K55** 原理图绑网标（电气连接声明）与 PCB 布线（DRC）是两层，B 类"应接线"不能因 DRC 瓶颈拖延不连、也不能靠标 NC 掩盖；**K56** Type-C 16P 的 DP1/DP2(A6/B6)、DN1/DN2(A7/B7) 正反插两对都要接同一网（只接一对则反插失效），pin1/2/3/4 是机械固定脚非信号；**K57** 原理图改动后必须 `importChanges(undefined,true)` 同步 PCB，否则网表↔PCB 脱节，同步后新增 No Connection 是如实显性化须记入 DRC 变化、不放宽断言。
