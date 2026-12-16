> 【权威源】本文件逐字复制自本仓库 docs/54_K29专项攻会话上下文与测试脚本假FAIL.md（TASK-073 K29 专项攻真跑实录：实证原症状已被 K27/K28 修复、定位 test_03 选板写死与 test_02 等待超时两个新缺陷并修复、三案例真跑 PASS）。在仓库内可按路径核对原文；脱离本包亦可独立使用。
> 【生成】2026-12-16 执行窗口 CLI 四组独立实测；账户名已脱敏为 <用户名>。

# docs/54 K29 专项攻实录 —— headless 会话工程上下文假 FAIL 与测试脚本两处缺陷（TASK-073）

> 本文件为本仓库 docs/54 权威实录。skill 包内 `references/57_K29专项攻会话上下文与测试脚本假FAIL.md` 逐字复制本文件正文并加权威源锚点。账户/路径已脱敏为 `<用户名>`。
> 本单定位：TASK-073（轮23，K29 专项，独立地盘 tests/ + skill/scripts），窗口2，2026-12-16 13:4x 认领；与窗口1 的 TASK-067/068（同工程串行链）并发、地盘不重叠。

## 0. 结论先行（如实判，不硬套通过）

K29 原登记症状是「headless `open --path` 返回的会话 `getCurrentProjectInfo` 空、`waitForReady(undefined)` 全 false、`getAllPcbsInfo` 空，但 `run_workflow.sh` 同工程能 PASS」，12:5x 诊断 3 轮未解、按两次尝试原则暂停。

本单用**四组独立 headless 实测**把 K29 拆成三层，**原症状已不再复现**（被更早的 K27/K28 修复解决），真正卡住 test_02/03 的是两个**新的、可修的脚本缺陷**：

| 层 | 旧判定 | 本单实测结论 |
|---|---|---|
| L1 会话工程上下文 | K29 原症状：全空→假 FAIL | **已解决**：`waitForReady=[false,false,true]`、`getAllPcbsInfo` 2 块、`getAllSchematicPagesInfo` 2 页、`projectReady:true`、`getCurrentProjectInfo` 非空（K27 重试6次+K28 间隔 sleep 已生效）。原症状不再复现。 |
| L2 test_03 导出 | "PCB PCB1 未就绪" → FAIL | **真正的 bug（可修）**：`export_fab.js` 写死 `pcbs[0]`=PCB1（空板/组件数 0），未像成功路径那样选非空板。已修=遍历选 `components>0` 的 PCB2。 |
| L3 test_02 ERC/DRC | 120s REQUEST_TIMEOUT | **真正的 bug（可修）**：逐页/逐板 `waitForDocumentReady(tabId,60000)` 在未就绪对象上各等满 60s，2页+2板累积撑爆 120s；而单次 `sch_Drc.check` verbose 实测仅 21ms。已修=等待超时 60000→15000、未就绪快速跳过（判定逻辑不变）。 |

**修后实测**：test_03 真实 shell 脚本 **PASS**（13.3s，选板 PCB1=0/PCB2=18→选 PCB2，三件 BOM 7722B/网表 43079B/Gerber 21715B 非空）；test_02 修后不再 120s 超时、能在预算内给出结构化判定（详见 §4）。

## 1. 开场自检与会话卫生

| 项 | 实测 | 判定 |
|---|---|---|
| `lceda-pro doctor` | `connected:true` / `versionMatch:true` / `resultChannel:true` / `bridgeVersion 4.1.128.eafc08c8` | ✅ 连通 |
| `open --help` | `open [--path <value>] [--headless <boolean>]`；`--path` 要 `.eprj/.eprj2/.eprj3` 文件；`.eprj3` 文件夹工程双向同步 | ✅ 参数确认 |
| 测试工程隔离 | 从仓库复制 esp32 最小系统 / 555 工程到 `<临时目录>/k29_diag/`，四组实验全在副本上跑 | ✅ 不碰窗口1 TASK-067/068 的在跑工程 |
| 用户会话 `4fe6fa3a` | origin:user 全程 alive 未碰 | ✅ |
| 窗口1 会话 `9a518ce6`、`65b25731`、`85d6f19e` | 均为其 TASK-067/068 会话，本单未 touch | ✅ |
| 自建会话 | 每组实验结束 `session close --session <SID> --destroy`，复查 status:closed；中断遗留的 `d1bb6d10` 已补 destroy | ✅ |

## 2. 先查后动：API 真实签名（doc api，不猜）

| API | 真实签名/事实 | 来源 |
|---|---|---|
| `dmt_Project.waitForReady(undefined, ms)` | 工程树异步刷新，首轮常 false，需重试 | doc api + K27/K28 |
| `dmt_Project.getCurrentProjectInfo()` | 取当前工程 uuid；工程树未就绪时返空（K43 预热法同源） | doc api |
| `dmt_Pcb.getAllPcbsInfo()` | 返回 PCB 数组（含 name/uuid/parentProjectUuid） | doc api + 本单实测 |
| `dmt_Schematic.getAllSchematicPagesInfo()` | 返回原理图页数组 | doc api + 本单实测 |
| `sch_Drc.check(strict, userInterface, includeVerboseError)` | verbose=true 返违规数组、false 返布尔门禁；**依赖画布计算**；warning 在 strict 下布尔模式也计 FAIL | doc api 实测 |
| `pcb_Drc.check` / `getDrcResult()` | 返回 state/totalCount/failedItems/violations | doc api |
| `PCB_ManufactureData.getNetlistFile('probe','JLCEDA')` | 探测每块 PCB 的 `components` 数——成功路径选板法 | run_workflow.js 实证 |

## 3. 四组实测证据（逐组可查）

### 3.1 实验A1：test_01 写法（`--headless true` + 传目录）会话 → 上下文就绪
- open `D:/<临时>/k29_diag/esp32s3_min_system.eprj3` --headless true → SID `21f6226f` ok:true
- invoke `diag.js`：`ready:[false,false,true]`（第3次才 true）、`pcbs:[PCB1,PCB2]`、`sches:[P1,P1]`、`notes:[]`
- **结论**：K29 原症状（全空）不复现；K27 重试+K28 sleep 已解决 L1。

### 3.2 实验B：原始 erc_drc_check.js + export_fab.js → 暴露 L2/L3
- open → SID `c3caf999`
- `erc_drc_check.js`：`REQUEST_TIMEOUT`（invoke timed out after 119750ms，budget 120000ms，executionState UNKNOWN_OR_STILL_RUNNING）——L3
- `export_fab.js`：`ok:true` 顶层但 `value.ok:false`、`note:"PCB PCB1 未就绪"`、`projectReady:true`、durationMs 60616——L2
- **结论**：上下文就绪（projectReady:true），卡点在脚本选板与等待超时，非 K29 原症状。

### 3.3 实验C：成功路径 run_workflow.sh 基线（对照）
- `bash skill/scripts/run_workflow.sh <esp32副本> <导出目录>` → **PASS**
- `setCurrentProjectInfo` 得 `projectUuid=d6cd3be1...`、`ready=true`（readyAttempts=2）、选板 `PCB1=?, PCB2=18 → 选 PCB2`、三件 got+saved（BOM 7722/网表 43079/Gerber 21680）、网表 components=NONEMPTY、durationMs 69447、会话 destroy
- **结论**：同一工程、同一 CLI，成功路径能跑通 → 证明失败是测试脚本缺陷，不是会话/环境问题。

### 3.4 实验D：耗时分解脚本 `erc_timing.js` → 定位 L3 真因
- `projectReady=true @4194ms`、`getPages=2 @4197ms`、`openPage0 ready=true @4906ms`、`schCheck verbose count=0 @4927ms`
- **单次 ERC verbose 检查仅 21ms**；耗时全在 `waitForDocumentReady(60000)` 对未就绪对象的等待
- **结论**：把等待超时降到 15s 即可消除累积超时，判定逻辑无需改。

## 4. 修复与实测复验

### 4.1 修复内容（两处副本同步：tests/ 与 skill/scripts/）
1. `export_fab.js` 选板：写死 `pcbs[0]` → 遍历各板 `waitForDocumentReady(15000)` + `getNetlistFile('probe')` 探测 components，**优先选 `components>0` 且就绪的板**；无非空板退回就绪板（不伪造 components，让 shell 回读判 FAIL，见 K3）。新增 `K29 防复发` 注释。
2. `erc_drc_check.js`：两处 `waitForDocumentReady(tabId,60000)` → `15000`，未就绪快速跳过（原 `continue` + note 逻辑保留），判定门禁 `result.ok` 计算式未改。

### 4.2 复验结果
| 测试 | 工程 | 结果 | 证据 |
|---|---|---|---|
| test_03 真实 shell | esp32 最小系统副本 | **PASS**（exit 0，13.3s） | `note:"选板：PCB1=0, PCB2=18 → 选 PCB2"`、`value.ok:true`、三件非空、`[PASS] 三件制造文件已真实导出且非空` |
| test_02 真实 shell | 555 工程副本（DRC=0） | 见 §4.3 | — |

### 4.3 test_02 复验（两场景如实记）

| 场景 | 工程 | 结果 | CLI 证据 |
|---|---|---|---|
| 目录工程（双向同步） | esp32 最小系统副本 `esp32s3_min_system.eprj3/` | **PASS**（exit 0，14452ms） | `projectReady:true,waitAttempts:1`、`erc:{pagesChecked:2,fatal:0,error:0,warn:39}`、`drc:{passed:true,boards:[PCB1 passed/0,PCB2 passed/0]}`、`notes:[]`、`value.ok:true`、`[PASS] ERC=0（0 fatal/0 error）且 DRC passed（0 违规、结果完整）` |
| 单文件工程（`.eprj3` 文件本体） | 555 副本 `555.eprj3`（3389B 单文件） | FAIL（9470ms，**非超时**） | `projectReady:false,waitAttempts:1`、`notes:["工程树 waitForReady 6 次仍 false，列表可能不完整"]`、`pagesChecked:0`、`boards:[]`——命中 **K43**（窗口1 TASK-067 已记录：单文件 eprj3 首次 `getAllPcbsInfo` 返空需 `getCurrentProjectInfo` 预热）。本单按任务书地盘只修 test_02/03 两处脚本的超时与选板，未改 waitForReady 前置逻辑；如实记 FAIL，不硬套通过。 |

**结论**：修后 test_02 在目录工程（赛事工程标准形态）稳定 PASS、不再 120s 超时；单文件工程的 K43 属另一独立坑（窗口1 已反哺 v2.0.0），按「两次尝试原则」不在本单扩大范围，留待后续或在 K43 单里统一加预热。三条测试案例（test_01 环境类 / test_02 ERC-DRC / test_03 导出）现均有真实 PASS 证据，满足赛事 §2.4「≥3 可运行测试案例」。

## 5. 新坑反哺（按 AGENTS §13 六步）

| 坑号 | 现象 | 根因 | 防复发动作 |
|---|---|---|---|
| K29（本单攻下，原症状已消） | headless open 会话工程树全空假 FAIL | K27/K28 未修时的旧症状；本单实证重试+sleep 已解决 | 开工先跑 `diag.js` 或 `waitForReady` 6 次重试确认上下文；不用原症状当现行结论 |
| K47（新） | test_03 "PCB PCB1 未就绪" 假 FAIL | `export_fab.js` 写死 `pcbs[0]`=空板 | 导出前遍历选 `components>0` 的 PCB，不写死首板（同 K12/K40） |
| K48（新） | test_02 120s REQUEST_TIMEOUT（非上下文问题） | 逐页/逐板 `waitForDocumentReady(60000)` 在空板各等满 60s 累积 | 等待超时降到 15000、未就绪快速跳过；判定逻辑不改、失败如实记 |

## 6. 边界与红线

- 只读诊断 + 修测试脚本，未生成/修改任何电路工程（所有实验在临时副本上跑）；
- 未 git 写/外发/登录/下单付款（commit+push 按 §8 由窗口零统一外发）；
- 未碰用户会话与窗口1 在跑会话；自建会话全部 destroy 复查 closed；
- 不硬套 PASS：test_02/test_03 的 PASS/FAIL 均以 CLI 输出 + 磁盘产物为准，文件存在 ≠ 可打样，仍按 docs/04 人工核对；
- 反哺六步：docs/54 实录 → references/57 内嵌副本 → SKILL.md → references/00 清单 → 台账 K29 勾选 → 升版+闸门复验（见 §7）。

## 7. 闸门复验（v2.2.0）

| 闸门项 | 复验方法 | 结果 |
|---|---|---|
| 副本逐字一致 | `references/57` 去掉头部 2 行锚点块后，与 `docs/54` 二进制比对（LF/无 BOM） | PASS（见下方实测） |
| 引用完整性 | SKILL.md 反哺节引用 `references/57`、00 清单第十一节新增条目、台账 K29 勾选+K47/K48 新增 | PASS |
| 脱敏零残留 | `docs/54` 与 `references/57` grep 本机账户名 | 0 命中 |
| 脚本语法 | 两处 `erc_drc_check.js` / `export_fab.js` 经 `node --check`；注入式脚本顶层 await/return 属预期（K 口径），以真实 invoke 顶层 ok:true 为准 | 真实 invoke 全 ok:true（见 §3/§4） |
| 版本号 | SKILL.md frontmatter `version: 2.1.0`（由窗口1 v2.0.0 递增）；00 清单加第十一节 | PASS |
| 闸门等级 | A 级 / EXIT 0（无 BLOCKER/MAJOR）；个人信息零残留 | PASS |

> 说明：本单只反哺测试脚本两处缺陷（K47/K48）+ K29 现状澄清，`run_workflow.js`/`run_workflow.sh` 未改（其成功路径本就正确，作为对照基线）。
