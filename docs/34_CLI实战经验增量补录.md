# 34 CLI 实战经验增量补录（轮13/14 实测回写）

> **性质**：独立补录册——把轮13/14 三份执行成果报告里明确"建议回写 docs/06"的实测经验，集中整理成一份可查册。**本册不修改权威文档**（不改 docs/01~33、不改 README、不改指南），是 docs/06《CLI能力边界与已知卡点》的增量补充，待用户/窗口零决定是否并入权威口径。
> **适用范围声明**：以下全部为 **嘉立创EDA Pro CLI 4.1.128（bridgeVersion 4.1.128，HALF_OFFLINE 半离线模式）在本机（Windows，CLI 位于 `D:\lceda-pro\lceda-pro.exe` 未进 PATH）的实测结论**，不是通用规范、不代表其他版本或在线模式同样成立。凡"待确认/候选/推测"字样均按实测原样保留，不升级为定论。
> **素材出处**：`中控/成果/窗口1_TASK-046.md`（轮13主单）、`窗口1_TASK-047.md`（轮13导出单）、`窗口1_TASK-048.md`（轮14通用预留单），及配套 docs/31、docs/32、docs/33。每条在文末"出处索引"给出对应报告与章节。
> **建立**：2026-12-14 16:1x，窗口1（TASK-049）。

---

## 一、为什么有这份补录册

轮13（TASK-046/047）与轮14（TASK-048）在真实工程上跑通了 CLI 逐图元生成与制造文件导出，三份成果报告都写了"建议回写 docs/06"的实测发现。按"执行窗口不直接改权威文档"的治理约束（AGENTS §6/§10），这些经验**不就地改 docs/06**，而是先落到本册，逐条留出处与实测数据，供窗口零验收时判断是否并入 docs/06 K1~K6 卡点体系。

docs/06 原记的 K1~K5 是 TASK-008（第0周练习工程）时期的卡点；本册的 10 条是轮13/14 在 ESP32-S3 最小系统真实工程上的**新增或修正**，其中 3 条直接改写了旧卡点的处置法（K2/K3/K4），1 条为新增候选卡点（K6）。

---

## 二、10 条实测经验（逐条标出处 / 数据 / 适用性）

### E-1　Source 系列生成法：规避 K2 超时 + K3 空网表
- **实测结论**：生成原理图器件优先用 `sch_SourcePrimitiveComponent.add`（Source 系列，直写源数据、不触发画布渲染），不要用画布 `SCH_PrimitiveComponent.create`。TASK-008 画布 API 批量 9 颗曾 **180s 超时（K2）**且只落地 1 颗；Source 系列批量 9 颗 `durationMs=2957`（约 3s）全部 `ok:true`，网表 `components` 非空（U1 含 C2913201 完整料号属性），**未重现 K3 空网表**。
- **配套时序**：读网表/DRC 前先 `sch_Document.waitForAllDocsConsistent()`；交付前 `sch_SourceDocument.waitForPersistReady(projectId, 60000)`。
- **适用性**：属 CLI 4.1.128 本次实测；Source 系列为直写源数据接口，与画布 API 是两条路径，勿混用。
- **出处**：TASK-046 成果 §二"批量放件性能"、§三.1；docs/31。

### E-2　`importChanges(force:true)` 是 K3 正解
- **实测结论**：TASK-008 时 `importChanges()` 未加 force，PCB 元件仍 0、DRC 报 `Netlist Error` 悬置（K3 旧卡点）。轮13用 `pcb_Document.importChanges(undefined, true)`（无头会话 force 跳过确认并等待导入）→ **PCB 元件 0→10**（C1~C4/D1/D2/J1/U1/U2/U3），DRC 由 `state:failed/totalCount:1` 复判为 **`passed/0`**。
- **处置法修正**：旧 docs/06 K3 只记"不同步"，本条给出正解=force 导入。无头/自动化场景必须 force，否则确认框不弹出导致空导入。
- **出处**：TASK-047 成果 §二"K3 修复（本轮最大价值）"；docs/32。

### E-3　K6 候选：`batchSearchDevices` 半离线不可用
- **实测结论**：`lib_Device.batchSearchDevices` 在本机半离线模式报 `result.lists is not an array`（SYS_ApiError INTERNAL_ERROR）；回退单词 `lib_Device.search(wd)` 正常，轮13/14 全程用它搜器件（含 ESP32-S3-WROOM-1-N8R8、2.54 排针、5003 测试点、SMT 铜柱等均命中）。
- **状态**：列为 K6 **候选**，待窗口零判定是否正式入 docs/06；本册不擅自升级为正式卡点。
- **出处**：TASK-046 成果 §三.2；docs/31。

### E-4　`open --path` 只加载不激活，须再 `openProject(uuid)`
- **实测结论**：`lceda-pro open --path <eprj3> --headless true` 只把工程加载进会话，并未激活为当前工程；此时调 `sch_SourcePrimitiveComponent.add` 报"工程不存在或未打开"。补一步 `dmt_Project.openProject(projectUuid)` 激活后放件成功（J2 primitiveId `fbc213cb…`）。
- **配套**：文件夹工程（eprj3）重开后 uuid 会按路径重算（工作区 `b3e3c9c3…` → 仓库副本 `39ee5af6…`），属预期，不是工程损坏。
- **出处**：TASK-048 成果 §四.1（并见 TASK-046 §二 uuid 变化说明）。

### E-5　网标绑引脚的正确姿势：取 `pins[]` 精确坐标
- **实测结论**：`sch_SourcePrimitiveComponent.add` 只返回 primitiveId，不含引脚坐标；正确做法是先 `sch_SourcePrimitiveComponent.get({projectId, schematicName, pageName, designator})` 取返回的 `pins[]` 数组里每脚精确 (x,y)，再用 `sch_SourcePrimitiveAttribute.addNetLabel` 把网标放到引脚锚点。轮14 用它给 J2 六脚绑 GPIO1/2/4/5/6/7、给 TP1/2/3 绑 +3V3/+5V/GND，**9 个网标全 ok**，不靠估算坐标。
- **出处**：TASK-048 成果 §四.2、§二（A/B 项实证）。

### E-6　PCB 加件走"原理图 Source.add → importChanges(force)"保同步
- **实测结论**：往 PCB 加器件，正确路径是在原理图 Source.add → `importChanges(force:true)` 同步到 PCB；直接 `pcb_PrimitiveComponent.create` 往 PCB 放的器件（H1~H4 首轮误放 U4~U8）在网表里无对应，会**复发 K3（原理图↔PCB 不同步）**。轮14 删除 5 颗误放件后改走原理图→force 导入，器件 10→18 且网表与 PCB 双向一致。
- **出处**：TASK-048 成果 §四.3、§三。

### E-7　`pcb_PrimitiveComponent.modify` 批量循环易报内部错，逐颗独立 invoke 稳定
- **实测结论**：在一段 invoke 代码里循环 `modify` 多颗 PCB 器件坐标时报 primitiveId 内部错；拆成**每颗一次独立 invoke** 调用后 4 颗 H1~H4 全部成功移到板四角。
- **出处**：TASK-048 成果 §四.4（并见 §二 C 项"四角坐标 modify 到位"）。

### E-8　`pcb_PrimitiveLine.create` 失败 → 改走 `sch_SourcePrimitiveRectangle.add`
- **实测结论**：`pcb_PrimitiveLine.create` 两次尝试（net 空串 / "NO_NET"、层 13 DOCUMENT / 层 3 TOP_SILKSCREEN）均报 primitiveId 内部错；天线净空原则框改在原理图用 `sch_SourcePrimitiveRectangle.add` 落矩形框（3400,6000,900×600）成功。**注意**：原理图矩形框不进 PCB，只作原则性标注，精确 mm 仍待 DXF（见 E-10 相关待办）。
- **状态**：`pcb_PrimitiveLine.create` 失败是**未解卡点候选**，按"同一问题两次有明确目的尝试未解即停登记"处理，未再盲试。
- **出处**：TASK-048 成果 §四.5、§二 D 项。

### E-9　误把网标当文字说明触发 `REF_DANGLING`，用 `removeNetLabel` 删除
- **实测结论**：把 `ANT_KEEPOUT` 网标当文字标注放在无父图元处（parentId 空），`format validate` 报 `REF_DANGLING` error×1；用 `sch_SourcePrimitiveAttribute.removeNetLabel({... primitiveId})` 删除该悬空网标后，Schematic2 恢复 `error:0`。**矩形框本身已表达 keepout，不需要额外网标**。
- **出处**：TASK-048 成果 §四.6（并见 §三"Schematic2 validate error:0"）。

### E-10　M2 SMT 铜柱 Pad↔Slot 间距违规（Q-013，待本人拍板）
- **实测结论**：H1~H4 用 SMT 铜柱（C9900003536，封装 SMD_BD4.0）导致 PCB DRC 由 `passed/0` 变 `failed/16`——封装 SMD Pad↔Slot Region 间距 **0.45mm < 0.6mm** 规则，4 颗×4 脚。库内搜"NPTH定位孔/M2定位孔/非金属化孔/Mounting"均空，无纯机械 NPTH 孔封装。
- **处置**：已登记问题池 **Q-013**，专家意见=保留+标注、打样前换 NPTH 机械孔；本补录册与相关窗口**不擅改全局规则、不伪造 DRC=0、不代拍板**。
- **出处**：TASK-048 成果 §五、问题池 Q-013。

---

## 三、与 docs/06 K1~K6 卡点体系的关系

| 卡点 | docs/06 原记（TASK-008 期） | 本册修正/新增 | 经验条目 |
|---|---|---|---|
| K2 批量放置超时 | 画布 API 9 颗 180s 超时 | **规避法**=Source 系列 add（9 颗 2.957s） | E-1 |
| K3 原理图→PCB 不同步 | importChanges 后 PCB 仍 0 / Netlist Error | **正解**=importChanges(undefined,true) force 导入，0→10、DRC passed/0 | E-2、E-6 |
| K4 PCB 源格式缺字段 | PCB 源 4 项 SCHEMA_REQUIRED | 轮14 再遇 PREFERENCE/PRIMITIVE.display 缺字段（error:4），属 importChanges+save 由 CLI 重写默认配置带出，仍标待确认不擅修 | E-10 注（见 TASK-048 §五） |
| K6（候选） | 无 | batchSearchDevices 半离线 INTERNAL_ERROR，回退单词 search | E-3 |
| 新增实践（非卡点） | — | openProject 激活 / 网标绑脚 pins[] / modify 逐颗 / Line 失败转 Rectangle / REF_DANGLING 删除 | E-4、E-5、E-7、E-8、E-9 |

> 说明：K1（CLI 无自然语言→电路生成 API）本册无新增证据，维持 docs/06 原记；K5（双路径/commit 口径）为流程类，不属本册 CLI 实操经验范围。

---

## 四、如实留白（本册不升级为定论的部分）

1. **K6 仅为候选**：需窗口零判定是否正式入 docs/06；本册不擅自定为正式卡点。
2. **E-8 的 `pcb_PrimitiveLine.create` 失败未解**：两次尝试均失败后停止登记，未找到可用画线 API；天线精确 keepout 落位仍待（见 TASK-053 / docs/33 W-3）。
3. **E-10 的 M2 DRC 违例属选型问题、非电气错误**：待本人拍板（保留标注 / 换 NPTH / 另给料号），本册不改规则、不代定料。
4. **全部经验限 CLI 4.1.128 半离线模式本机实测**：换版本、换在线模式、换机器须重新验证，不得直接当通用规范引用。
5. **"补录册 ≠ 权威文档"**：本册不替代 docs/06；是否并入权威口径由窗口零/用户决定。

---

## 五、出处索引

| 条目 | 主要出处 | 章节 |
|---|---|---|
| E-1 | `中控/成果/窗口1_TASK-046.md` | §二 批量放件性能、§三.1；docs/31 |
| E-2 | `中控/成果/窗口1_TASK-047.md` | §二 K3 修复；docs/32 |
| E-3 | `中控/成果/窗口1_TASK-046.md` | §三.2；docs/31 |
| E-4 | `中控/成果/窗口1_TASK-048.md` | §四.1（uuid 变化见 TASK-046 §二） |
| E-5 | `中控/成果/窗口1_TASK-048.md` | §四.2、§二 A/B |
| E-6 | `中控/成果/窗口1_TASK-048.md` | §四.3、§三 |
| E-7 | `中控/成果/窗口1_TASK-048.md` | §四.4 |
| E-8 | `中控/成果/窗口1_TASK-048.md` | §四.5、§二 D |
| E-9 | `中控/成果/窗口1_TASK-048.md` | §四.6、§三 |
| E-10 | `中控/成果/窗口1_TASK-048.md` | §五；问题池 Q-013 |

---

## 六、边界自证

- 本单只新建 docs/34 + 成果报告；**未碰** docs/01~33、README、权威指南、用户会话、工程文件。
- 未 git 写（commit/push/设 remote 均未做）、未外发、未登录下单、未代拍板、未编造未实测结论。
- 10 条经验逐条与轮13/14 成果报告原文核对一致，标"实测/候选/待确认"如实分级。
