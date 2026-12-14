# 43 M2 安装孔换料 DRC 复验实录（TASK-058 · Q-013 闭环）

> 建立：2026-12-14 16:6x（执行窗口1，TASK-058）。用户拍板 Q-013 路径①（换 C9900004684 并重跑 DRC），把 TASK-048 埋下的 M2 SMT 铜柱间距违规实跑修复。
> 权威口径：料号/几何查证=docs/37（TASK-052 实证）；改前基线=docs/33 §5.2/§8；工作流=skill/SKILL.md；不伪造/不代拍板=AGENTS §5、中控/硬件设计专家能力 §八。
> 边界：只改 TASK-046 原工程 Schematic2（H1~H4 换料）+ PCB2（importChanges 同步）；不碰权威指南/README/docs/01~42；不 git 写、不外发、不登录下单、不改全局 DRC 规则、不代拍板。

## 1. 改前基线（如实）

| 项 | 值 | 出处 |
|---|---|---|
| H1~H4 现状料号 | SMT铜柱m2*φ4*L6+φ0.8*1.2 / C9900003536，footprint SMD_BD4.0-L4.0-W4.0-D0.8 | docs/33 §5.2 |
| 四角坐标 | H1(60,-2940)、H2(1830,-2940)、H3(60,-130)、H4(1830,-130) | docs/33 §5.2（基于核心包围盒 X[190,1699]/Y[-2802,-281] 外扩） |
| 改前 PCB DRC | **failed / totalCount=16 / failedItems=0** | 本单实跑（见 §3 命令），与 docs/33 一致 |
| 违规类型 | `Safe Spacing`、SMD Pad ↔ Slot Region、minDistance≈0.46mm < clearance 0.6mm | 本单实跑 violations[0]：`ruleName=copperThickness1oz`、`errorType=Safe Spacing`、`minDistance=0.46196`、`clearance=0.6` |
| 改前源大小 | PCB2.epcb2=521038B、Schematic2/P1.esch2=669648B | 本单 `wc -c`（改前临时备份已核、后清理） |

> 说明：Q-013 原表述"库内无 NPTH 封装"已被 docs/37 修正（库内有名为 NPTH_4.4 但 plated:true 非真 NPTH）；本单按用户拍板路径①换 C9900004684（TH 单焊盘通孔、非 NPTH），不宣称"真 NPTH"。

## 2. 换料决策与料号出处（不编造）

- **目标料号**：`M2铜柱` / **C9900004684**（立创扩展库，lib `0819f05c4eef4c71ace90d822a990e87`）——本单 `lib_Device.search("M2铜柱")` 实查 found=1、id=C9900004684（首次按料号搜 "C9900004684" 报"库列表未初始化"，冷启动 2 秒内，第二次按名称搜成功，如实记录）。
- **几何实证（引 docs/37，未重复测）**：单 PAD、ELLIPSE、孔径 98.426mil≈2.50mm、焊盘 177.165mil≈4.50mm、Multi-Layer；plated:true（PTH 金属化通孔）；环宽≈(4.50−2.50)/2=1.0mm > 0.6mm → 单焊盘无 SMD Pad↔Slot 间距问题，预期过 DRC（**预期≠结论，本单实跑验证**）。
- **路径**：用 `SCH_SourcePrimitiveComponent.replace`（原理图源替换，保位号 H1~H4）→ `pcb_Document.importChanges(undefined,true)` 同步 PCB——遵循"原理图→PCB 同步"正解，避免 PCB 直放复发 K3（docs/34 E-6）。**不改全局 0.6mm 间距规则**。

## 3. 操作步骤、命令与真实返回

| 步 | 命令/调用（独立 headless 会话 `b3202af0…`） | 真实返回 |
|---|---|---|
| 0 自检 | `lceda-pro doctor` | ok:true、connected:true、versionMatch:true（resultChannel:null，其余窗口刚用过、未阻塞） |
| 1 就绪激活 | `getCurrentProjectInfo`+`waitForReady(uuid,60000)`+`openProject(uuid)` | uuid `39ee5af6…`、name「ESP32最小系统demo_」 |
| 2 改前基线 | `pcb_Drc.checkDetailed({includeGroups:true})` | **state:failed、totalCount:16、failedItems:0**；违规 Safe Spacing 0.46<0.6 |
| 3 读目标 primitiveId | `sch_SourcePrimitiveComponent.get({projectId,schematicName:"Schematic2",pageName:"P1",designator:H1~H4})` | 拿到 4 个 primitiveId（33ed71e1/dd5f879d/1e5cade0/dd7af31a…），各 pins:1 |
| 4 替换 | `sch_SourcePrimitiveComponent.replace({projectId,schematicName:"Schematic2",pageName:"P1",primitiveId,libraryUuid:"0819f05c…",name:"M2铜柱"})` ×4 | **4 颗全 ok:true、code:null**（内部容差判定通过，无 REPLACE_REJECTED） |
| 5 等异步+画布一致 | 等 1.3s → `waitForAllDocsConsistent` | consistent:true、H1~H4 仍各 pins:1（位号保留） |
| 6 同步 PCB | 打开 PCB2 → `pcb_Document.importChanges(undefined,true)` → 等 2s | imported:true、PCB 器件 18 颗（原 10 + J2/TP1-3/H1-4 齐全） |
| 7 **改后 DRC（实跑）** | `pcb_Drc.checkDetailed({includeGroups:true})` | **state:passed、totalCount:0、failedItems:0、violations:[]** |
| 8 保存+回收 | `sch_Document.save`+`pcb_Document.save`；`session close --destroy` | 两 save true、session status:closed |
| 9 格式校验 | `format validate` 四源 | Schematic2/Panel/Schematic1 error:0；PCB2 error:4（K4 类） |

改后源大小：PCB2.epcb2=513853B（改前 521038）、Schematic2/P1.esch2=667667B（改前 669648）——改动真实落盘。

## 4. 改前/改后对照（核心结论）

| 项 | 改前 | 改后 | 判定 |
|---|---|---|---|
| H1~H4 料号 | C9900003536（SMT 铜柱，SMD Pad+Slot） | **C9900004684（M2铜柱，TH 单焊盘通孔）** | ✅ 替换成功（ok:true×4） |
| PCB DRC state | failed | **passed** | ✅ 实跑通过 |
| totalCount | 16 | **0** | ✅ 16 项间距违规全消 |
| failedItems | 0 | 0 | ✅ 检查完整 |
| PCB 器件数 | 18 | 18 | ✅ 无缺失 |
| Schematic2 validate | error:0 | error:0 | ✅ 保持 |
| PCB2 validate | error:4（K4） | error:4（K4） | 如实标：K4 类未变、不擅修 |

## 5. 风险与残留（如实，不把通过说成可量产）

- **C9900004684 是 PTH 金属化通孔、非 NPTH**：孔壁有铜；若赛后眼镜要求绝缘安装需加绝缘垫圈。孔径 2.5mm/焊盘 4.5mm 环宽 1mm，4.5mm 焊盘环需与板边/周边走线留距——具体边距按本人镜框结构设计定（docs/37 §4）。
- **未代拍板**：推荐料号经用户 Q-013 拍板；本单未登录商城、未下单、未付款；最终采购仍本人确认（docs/30 红项）。
- **K4 PCB2 error:4 仍在**：`importChanges+save` 由 CLI 重写默认配置带出 4×SCHEMA_REQUIRED（缺 preferenceConfig/display），属 4.1.128 格式差异；本单不擅改源文件，如实标待本人/窗口零判断（与 docs/42 TASK-057 复现结论一致）。
- **按 16:2x 新口径**：M2 属赛后 AI 眼镜机械件，本单闭环 Q-013 是"工作流演示素材/赛后待办"，**不阻塞比赛交付**、不新开打样精修单。
- **file 存在 ≠ 可打样**：ERC 仍未清零（SCH strict=false 悬空脚，docs/33/42）、docs/30 红项未全收口，打样仍本人决定。

## 6. 边界与真实性声明

- 所有命令、返回、数值均为本次真实执行；DRC 先 failed/16 → 后 passed/0 如实记录，未硬编码 PASS、未隐藏违规、未放宽全局间距规则。
- 未 git 写、未外发、未登录下单付款；只改工程 Schematic2/PCB2 + 新建本文；未碰权威文档；自建会话已 destroy 回收、未碰用户会话。
- 本单闭环 Q-013（用户拍板①），轮16报名整改三单 055/056/057 已全✅；本人重新提交报名仍须三单完成（已满足）+ 本次换料实证留痕。
