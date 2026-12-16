# 06 CLI 能力边界与已知卡点 + 第2周最小系统路线预研

> 建立：2026-12-13 18:47（窗口1，TASK-009）。
> 本文只固化**已实证的事实**与**方案预研**，不宣称已做出任何电路/板子，不编造命令与参数。
> 事实来源：① `中控/成果/窗口1_TASK-008.md`（第0周 CLI 测通实测，下文标 [T008]）；② 根目录《AI画PCB比赛-零基础完全指南.md》（标 [指南§x]）；③ `中控/成果/窗口1_TASK-002.md`（ESP32-S3 选型，标 [T002]）。

---

## 一、CLI 4.1.128 能力边界与已知卡点

### 1.1 能做什么——工具链 5/5 环节确实可用 [T008]

| 环节 | 状态 | 实测证据 |
|---|---|---|
| 建工程 | 可用 | `createProject("第0周练习_555呼吸灯")→uuid 27b439…d073ad`，落盘 eprj3 文件夹，`.eprj3/.esch2/.epcb2/.epan2` 齐全 |
| 原理图 | 可用 | `createBoard()→Board2`（含 Schematic2/PCB2）；`openDocument()+waitForDocumentReady()→true` |
| PCB | 可用（建文档/打开层面） | PCB2 可建可打开；`pcb_Document.importChanges()→true`、`save()→true`（但元件未同步，见 1.2） |
| DRC | 可用（能真实检查并报错） | `pcb_Drc.checkDetailed()` 返回结构化结果，如实报出 1 项 Netlist Error |
| 导出 | 可用 | `getGerberFile/getBomFile/getNetlistFile` 均 `ok:true` 且落盘：Gerber 4327B/9条目、BOM 206B、网表 847B |

- 前置自检：`doctor` 全绿（`connected:true`/`versionMatch:true`/`resultChannel:true`），版本 `4.1.128.eafc08c8` [T008]。
- CLI 装在 D 盘未进 PATH：**一律完整路径 `D:\lceda-pro\lceda-pro.exe` 调用**，裸 `lceda-pro` 找不到 [T008、任务书]。
- 会话纪律：CLI 自建 headless 会话用 `session close --destroy` 回收；用户自己开的编辑器会话不得 close/abort [T008]。

### 1.2 不能做什么 / 已知卡点——诚实清单 [T008]

| # | 卡点 | 实证 | 影响 |
|---|---|---|---|
| K1 | **无自然语言→电路生成 API** | `doc api --search` 搜 `AI/智能/生成/wish/generate/natural/nlp/chat/许愿` **全部 total=0** | 官方"许愿式"提示词**不能**在 CLI 层一次生成整板；电路只能靠 AI 逐图元搭或用户在 GUI 用内置 AI |
| K2 | **批量放置元件超时** | 9 颗元件串行 `sch_PrimitiveComponent.create` → 180s `REQUEST_TIMEOUT`；单颗 NE555 成功（约 2.3s，8 引脚可读，位号 U1） | 大规模摆件需每批 1~2 颗或另找批量接口 |
| K3 | **原理图→PCB 元件不同步** | `importChanges()→true` 但 `pcb_PrimitiveComponent.getAll()=0` | 网表 `components:{}` 空、BOM 仅表头、DRC 报 `Import Changes / Netlist Error`（state:failed，totalCount:1，两次一致） |
| K4 | **PCB 源格式校验 4 项 error** | `format validate` 对 CLI 自生成的 `PCB2.epcb2` 报 4 项 `SCHEMA_REQUIRED`（缺 `preferenceConfig`、`display` 等，recordIndex 133/138…）；原理图 P1.esch2 与 Panel1.epan2 均 error:0 通过 | 属 4.1.128 客户端版本格式差异，非手写引入；是否需修待用户/窗口零判断 |
| K5 | **工程落盘双路径** | CLI 工作区工程落在 `C:\Users\<用户名>\Documents\LCEDA-Pro\projects\`，另复制到 `D:\lceda-pro\测试工程\` | 两处并存，未删客户端原件（避免破坏工作区引用） |

### 1.3 由 K1~K5 得出的一条硬结论

第0周"555 呼吸灯+Type-C 充电"练习板：**工具链动作已完成，电气功能未实现** [T008]。任何把 CLI 当"一句话出整板"的预期都不成立——验证对象是"能否接入 CLI 跑通工具链"，不是"能否用 CLI 生成电路"（后者已实证不可行）。

---

## 二、第2周（12/28–1/3）ESP32-S3 最小系统路线预研

### 2.0 目标与既定口径

- 第2周目标：[指南§6]「AI 生成 ESP32-S3 最小系统（电源+下载+去耦）」，交付物「**原理图 ERC=0**」。
- 提示词原文 [指南§8.3]：「1. 新建工程，工程名称 ESP32最小系统demo；2. 放在当前项目文件夹下/<工程名>；3. ESP32最小系统，按最小尺寸，单面布局，2层板；4. 交付范围：原理图、PCB、BOM、网表、Gerber、STEP、原理图/PCB顶层底层、3D渲染等截图」。
- 最小系统必备模块 [指南§9.1]：主控（带 PSRAM）、3.3V 供电（峰值留余量）、EN 复位 RC、strapping 引脚（GPIO0/45/46）、下载口（USB-UART，D+/D- 90Ω 差分）、去耦（每电源脚 100nF + 整体 4.7–10µF）、天线净空。
- 选型基线 [T002]：推荐模组 `ESP32-S3-WROOM-1-N8R8`（8MB Flash+8MB PSRAM，板载天线）；Wi-Fi TX 峰值 340mA → LDO 额定建议 ≥500mA（工程推断，须查 LDO Datasheet）；最终料号/参数均标"待确认"，不编造。
- ⚠️ 本节**只做方案，不实际做板**（符合 TASK-009 边界）。

### 2.1 候选路线 A——等嘉立创专用 Agent

| 项 | 内容 |
|---|---|
| 做法 | 等官方"嘉立创专用 Agent"开放后，用自然语言许愿直接生成 ESP32-S3 最小系统，再用 CLI 验 DRC/导出 |
| 成立条件 | [指南§8.5] 官方预告专用 Agent 预计 **2026-12-20 前开放**；届时需确认该 Agent 是否覆盖"最小系统"提示词、能否导出 eprj3 |
| 已知卡点 | 截至本单（12-13）尚未开放；开放时间与能力均为官方预告，未实测；第2周 12/28 才开工，时间上大概率来得及但**不可打包票** |
| 操作主体 | 用户本人（许愿+确认工程信息）；AI 负责事后用 CLI 验 DRC/导出、写文档 |
| 风险 | 中——依赖第三方上线时间；若延期则第2周被卡。缓解：与路线 C 并行准备，Agent 一到即切 |

### 2.2 候选路线 B——纯 CLI 逐图元搭建

| 项 | 内容 |
|---|---|
| 做法 | AI 用静态图元 API 逐个放置主控/电阻/电容/Type-C/LDO，逐脚连线或网络标号，再 `importChanges`→DRC→导出 |
| 成立条件 | 库器件可搜（T008 已实证 `LIB_Device.search` 能搜到 NE555/TP4056/Type-C/阻容等真器件）；图元 create/wire 接口存在 [T008 探测] |
| 已知卡点 | K2 批量放置超时（须每批 1~2 颗）、K3 原理图→PCB 不同步（网表空、DRC Netlist Error）、无 NL→电路生成；逐脚连线工作量大，ERC=0 交付标准难度高 |
| 操作主体 | AI（逐图元+连线+导出）；用户本人只做最终核对与打样前的 Datasheet 复核 |
| 风险 | 高——K3 未解决前无法保证网表正确；ERC=0 目标可能反复失败。缓解：先单颗验证 importChanges 同步机制，通了再批量 |

### 2.3 候选路线 C——GUI 许愿 + CLI 验证（推荐）

| 项 | 内容 |
|---|---|
| 做法 | 用户在嘉立创EDA专业版**图形界面**用内置 AI 功能许愿生成最小系统（§8.3 提示词），生成后 AI 用 CLI 做 DRC/网表/Gerber 验证与文档固化 |
| 成立条件 | 用户本人能在 GUI 操作内置 AI（K1 已证 CLI 无此能力，GUI 是否有/好用需用户实测）；生成工程能被 CLI `doctor`+`doc api` 读取 |
| 已知卡点 | GUI 内置 AI 质量与可用性未实测；生成结果须人工核对 Datasheet（[指南§9.2] AI 第一版不能直接打样）；用户操作部分 AI 不代劳 |
| 操作主体 | 用户本人（GUI 许愿生成）；AI 负责 CLI 验证、DRC/导出、文档、问题登记 |
| 风险 | 中——依赖 GUI AI 效果；但把"生成"交给 GUI、"验证"交给 CLI，正好绕开 K1（CLI 无生成能力是最硬的卡点） |

### 2.4 推荐与理由

**推荐路线 C 为主线，A 为备选触发，B 仅作技术储备。**

1. **绕开最硬卡点**：K1（CLI 无 NL→电路生成，total=0 实证）无法通过调参绕过；C 把生成放到 GUI、验证放到 CLI，职责分明，最可能落地。
2. **贴合赛事口径**：比赛比的是"怎么驾驭 AI 的工作流"而非单靠 CLI（[指南§1.2]），GUI 许愿+CLI 验证正是可复现、可写进 README 的工作流。
3. **时间兜底**：[指南§8.5] 专用 Agent 预计 12/20 前开放（路线 A），第2周 12/28 开工；若 A 届时上线且好用，可无缝切换到 A，C 的验证/文档部分照用。
4. **风险可控**：路线 B 的 K3（原理图→PCB 不同步）未解前，纯 CLI 搭板难以达到"ERC=0"，不作为第2周主线，仅保留为"A/C 都不可用时"的兜底技术储备，并先攻 K3。

> 决策权在用户/窗口零：本文只给推荐与依据，不替用户拍板；A 是否上线、C 的 GUI AI 效果，均须用户实测后确认。

---

## 三、本单边界核验

- 内容全部取自 TASK-008 实证 + 官方指南 + TASK-002 成果，逐条标出处；无编造命令/参数、未宣称做出任何电路 [符合验收]。
- 两条候选路线均含成立条件/卡点/操作主体/风险，第三条含推荐理由 [符合验收]。
- 只新建 `docs/06`，未碰 `docs/01~05` 与 `README.md`；未执行任何 git 写操作（不 commit/push/设remote/回滚）；未联网外发、未登录、未填账号密码 [守 AGENTS §8 + 轮4红线]。
- 仓库工作区保持"仅本地新增文件、未 commit"状态（本单新增 docs/06 一个文件）。
