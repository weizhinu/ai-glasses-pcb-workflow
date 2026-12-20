# 零基础用 AI 许愿式开发 AI 眼镜主控板（ESP32-S3）的可复现工作流

> 统一参赛话题：#嘉立创EDA AI生态热身赛

## 这个项目是什么
一句话构想 → 用 AI Agent 自动拆解指标、选型、生成可编辑原理图/PCB/BOM，
需求变更后在原工程增量改版并闭环复验 ERC/DRC，最后打样出一块真实可用的板子。
**比赛看的不是电路本身，而是"怎么用 AI 驾驭硬件设计"的工作流**（官方原话见 docs/05）。

## 赛道与方向
- 赛道：AI Agent 赛道（必须接入大模型）
- 方向：许愿式硬件开发
- 载体：简化版 AI 眼镜主控板（ESP32-S3，带 PSRAM）
- 工具：嘉立创EDA专业版 CLI（lceda-pro，V4.1.70+）+ WorkBuddy Agent

## 参赛信息
- 比赛：嘉立创 EDA AI 驱动硬件开发工具生态热身赛
- 报名/提交：2026-12-03 ~ 2027-02-12；评审公示：2027-03-01 ~ 03-08
- 话题：#嘉立创EDA AI生态热身赛（本 README 与视频简介均保留）

## 环境安装（零基础照做）
1. 下载安装嘉立创EDA专业版（Windows x64，≥V4.1.70）：https://lceda.cn/page/download
2. 按官方文档配置 CLI 与 AI Agent：https://prodocs.lceda.cn/cn/api/guide/cli.html
3. 终端跑 `lceda-pro doctor`，确认 value.connected=true（需先打开编辑器窗口）
4. Git + GitHub 账号（提交硬要求）

## 快速开始（复现工作流）
1. 复制 prompts/00_官方配置.md 给 AI Agent 完成 CLI 配置
2. 用 prompts/01_练习_555呼吸灯.md 跑通第0周练习
3. 用 prompts/02_ESP32最小系统.md 生成主控板
4. 跑 tests/ 下 3 个测试案例验证产出

## 可加载工作流 · 审核整改实证
> 本节回应立项初审意见「交付偏提示词/工程/文档、独立执行入口和跨板能力不清、申报结果未经独立复现」——已补实证产物并入库，评委可逐项核验。

- **独立执行入口**：`skill/` 是可直接加载的 Agent Skill 包（`SKILL.md` 触发词 + `references/` 内嵌正文 43 份：39 docs + 4 prompts 逐字复制，见 `references/00_来源与版本清单.md` + `scripts/` + 安装说明），装上后一句话即可驱动"需求→选型→原理图/PCB→DRC→导出"全流程。设计说明见 `docs/40`，脱离仓库亦可加载（每份 reference 自带权威源锚点）。
- **跨板能力**：同一工作流除 ESP32-S3 眼镜主控板外，已在眼镜板以外工程（555 呼吸灯）复跑同一改版；两板网表差异、失败处置逐项记录于 `docs/41`，工程在 `projects/555_crossboard/`。
- **独立复现**：以全新独立会话重跑关键测试结果并附命令/返回/产物证据链，见 `docs/42`——核心结果通过；DRC/元件数两项与前次不一致，如实标注为 TASK-048 增量改版引入的因果，不伪造一致。
- **硬件变更复验**：M2 安装孔换料 C9900004684 后 DRC 由 failed/16 → passed/0 的实录见 `docs/43`。

## 目录说明
```
ai-glasses-pcb-workflow/
├── README.md                  # 本文件：中文README + 目标验收表 + 话题
├── LICENSE                    # MIT 许可证
├── .gitignore                 # 忽略临时/缓存/中间产物
├── skill/                     # 可加载 Agent Skill 工作流包（审核整改①：独立执行入口）
│   ├── SKILL.md               # 触发词/name/description（Agent 据此决定是否加载）
│   ├── 安装说明.md            # 仓库内 / 脱离仓库两种加载方式
│   ├── references/            # 内嵌正文 43 份（39 docs + 4 prompts）+ 00 来源清单（自带权威锚点，脱离仓库可读）
│   └── scripts/               # 工作流脚本
├── docs/                      # 需求指标/器件选型/设计说明/核对清单/工作流复盘
│   ├── 40_可加载工作流Skill包说明.md
│   ├── 41_跨板工作流实证与网表差异.md
│   ├── 42_独立复现证据链.md
│   └── 43_M2换料DRC复验实录.md  # 40~43 为审核整改实证（③④）
├── prompts/                   # 许愿式提示词（比赛核心资产）
│   ├── 00_官方配置.md
│   ├── 01_练习_555呼吸灯.md
│   ├── 02_ESP32最小系统.md
│   └── 03_迭代改版模板.md
├── projects/                  # 嘉立创EDA工程（.eprj3 文件夹工程）
│   ├── esp32s3_min_system/
│   │   └── esp32s3_min_system.eprj3/
│   └── 555_crossboard/        # 跨板实证工程 + exports 三件（审核整改②）
├── tests/                     # ≥3 个可运行测试案例
│   ├── test_01_project_created.sh
│   ├── test_02_erc_drc_clean.sh
│   └── test_03_fab_outputs_exist.sh
├── exports/                   # 制造文件归档（Gerber/Drill/BOM/STEP）
└── video/                     # 演示视频脚本与简介（话题标签）
    └── README.md
```

## 目标验收表
> 状态口径：✅=已实证完成（附证据）；⚠️=有实证但未全达目标（如实标注、不虚勾）；☐=待真板/本人现场验证。ERC/DRC 以 CLI 真实返回为准，**未达 0 不勾 PASS**。

| 验收项 | 目标 | 状态 | 证据 / 待办 |
|---|---|---|---|
| 仓库公开 | 公开仓库 + 中文 README | ✅ | `weizhinu/ai-glasses-pcb-workflow`（已 push 公开） |
| 连续 commit | 自项目启动起真实连续 | ✅ | 真实连续、持续分笔（截至 2026-12-20 11:0x 实测 99 条，以 `git log` 为准），非临近截止一次性上传 |
| 统一话题 | README+视频简介均含 #嘉立创EDA AI生态热身赛 | ✅ | 本 README 开头、`video/简介模板.md` 完整保留 |
| 可加载 Skill 工作流 | 独立执行入口 + 触发词 + 脱离仓库可用 | ✅ | `skill/`（43 份参考：39 docs + 4 prompts 逐字内嵌+权威锚点+安装说明）、docs/40；审核整改① |
| 跨板实证 | 眼镜板以外工程跑同一改版 + 网表差异 | ✅ | `projects/555_crossboard/` + docs/41（网表 components 空→非空 2 项、失败处置表）；审核整改② |
| 独立复现 | 全新会话重跑结果 + 差异如实标注 | ✅ | docs/42 全新会话证据链；核心结果通过，DRC/元件数两项差异如实标注改版因果；审核整改③ |
| 工具链测通 | doctor 连通 + 5/5 环节可用 | ✅ | `docs/07` 三家模型实测留证（14 图+6 产物）；`docs/06` §1.1 5/5 可用 |
| 物料核对 | 选型/参数逐项坐实 | ⚠️(部分) | `docs/10` #1~#6 官方出处坐实，5 项仍待确认逐项给查法 |
| 测试案例 | ≥3 个可运行且通过 | ✅(可运行) / ⚠️(提交前现场重跑) | `tests/` 三脚本已坐实并真跑（见下节）；V18 真工程已实测 ERC 0 error / DRC passed·0（docs/87）；提交前现场重跑须本人（`test_01` 脚本硬编码路径陈旧已记残留，TASK-109） |
| 原理图 ERC | 0 致命错误、0 错误 | ⚠️ | V18 新会话 ERC **0 error / 0 fatal**（第 1 页 total 0；第 2 页 252 条非电气 warning：超框/属性类）；warning 未达 0 如实标 ⚠️，**不勾 PASS**（docs/87） |
| PCB DRC | 0 错误、0 未连通飞线 | ✅ | **V18 新会话 DRC passed / 0 违规**（52 器件 / 239 焊盘 / 1111 线 / 166 过孔 / 2 覆铜 / 3 禁止区，2 层，盘中孔 0；TASK-108，docs/87）；`prefab_audit.py` 14/14 PASS；v17 的 F1~F9 终审与 DFM 报告（`*_v17`）为 v17 口径留档，**V18 版 DFM/丝印离线报告待按 V18 Gerber 重跑**；V18 角度微偏 117 段（13 段 >3mil）与真板核对见下注 |
| 封装与BOM一致 | 型号/引脚数逐项核对 | ⚠️ | V18 BOM 已导出并复核（36 数据行 / 数量合计 52 / 位号 52 唯一 / 唯一料号 33 / 虚拟料 12 行 16 件，docs/87）；`prefab_audit.py` 14/14 PASS（F3 位号/数量交叉）；实物/焊接前逐项核对与排母实插脚序仍须本人 |
| 电平安全 | 3.3V/5V 无错接 | ☐ | 待真板核对；设计口径见 docs/02、docs/09 |
| 天线净空 | keepout 区无铺铜/走线 | ☐ | 待导入模组 DXF 坐实精确 mm（docs/10 #6）；外壳四周≥15mm 已确认 |
| 制造文件导出 | BOM/网表/Gerber 齐全非空 | ✅(工具链+V18 真工程) | V18 四件导出：BOM 9407B / Netlist 119288B / Gerber 205338B（15 条目）/ 网表文件5.tel 55938B，仓库↔来源工作副本↔用户可见副本三方 md5 一致；`prefab_audit.py` 14/14 PASS；同会话重导四件内容零变化（5.tel 逐字节同、Netlist 仅 projectId 异、BOM 371 格 0 差、Gerber 归一化光圈后几何一致，docs/87）；**工厂 DFM 回执与打样下单须本人** |
| 演示视频 | 可正常查看，讲清过程 | ☐ | 脚本+简介+答问备稿已就绪（`video/`，2026-12-20 已按 V18 插拔版补录真板口径），视频须本人录制，AI 不代录 |

> **V18 闭环实证（2026-12-20，TASK-108，docs/87）**：工程已采用 **V18 插拔版**——52 器件，U1/U7 两条 1×22 排母（C56435446）+ U6 1×7 排母（C124418）+ MK1/MK2 1×6 排母（C40877），**5 座全排线外引**，板框 2700×3000mil（68.58×76.20mm，仍在免费券口径内）；新会话终验 **DRC passed / 0 违规**（52 器件 / 239 焊盘 / 1111 线 / 166 过孔 / 2 覆铜 / 3 禁止区，2 层，盘中孔 0）、**ERC 0 error / 0 fatal**（252 条非电气 warning）；同会话重导四件与来源件比对内容零变化；`prefab_audit.py` 14/14 PASS；四件与来源工作副本、用户可见下单包三方 md5 一致，网表逐网逐脚一致（52 器件 / 54 网 / 239 引脚，相连 202）。**如实列残留与质量债**：①仓库 `DFM实测报告_钢网与丝印_v17.md` / `DFM实测数据_v17.json` 仍对应 v17 Gerber，**V18 版 DFM/丝印报告待按 V18 Gerber 重跑，旧报告勿当 V18 用**；②V18 角度分类 other=117 段（13 段 >3mil 微偏，最长 IO46 508.2×0.9mil，未改板、如实留待评审）；③V18 线宽实测 5mil 5 段 / 7mil 618 段 / 10mil 269 段 / 20mil 198 段，电源主干 19.8~20mil，BAT_RAW 与 GND 走线 10/7/8.8mil；④`exports/网表文件3.tel`、`4.tel` 与 `采购清单_对外版_v16/v17.xlsx` 为旧版**勿用**，下单采用 `采购清单_对外版_v5.xlsx`（md5 `2767b335…`）与 `AIGlasses_v18r2_Gerber_20261220.zip`（md5 `1175bdb0…`，与 `exports/Gerber.zip` 同字节）；**打样下单/付款/签字/收板核对、MK1/MK2 与 U6 模块实插脚序、实物逐项核对仍须本人**；v17 审核链终审存档见 `docs/85`。

## 测试案例
三个脚本均已从占位框架坐实为**可运行**版本（2026-12-14 TASK-014 完成），并已用练习工程在 Git Bash 真跑验证：test_01 doctor 真连通；test_03 三件制造文件真实导出判 PASS；test_02 对有 1 项 DRC 错误的练习工程如实判 FAIL（**未硬编码 PASS**）。所有命令出自 `lceda-pro doc api` 一手实证，不凭记忆编造；确切参数现场以 doc api 签名为准 [指南 §8.1]。

> 前置：装嘉立创EDA专业版 V4.1.93+（DRC 详细接口所需）、lceda-pro 加入 PATH（本机 `D:\lceda-pro\`），用 **Git Bash** 运行；先打开一个编辑器窗口（doctor connected:true 前置）。

| 测试 | 安装/前置 | 运行命令 | 预期结果 |
|---|---|---|---|
| test_01 工程可打开 | doctor 连通 + 工程非空（非 0 字节占位） | `bash tests/test_01_project_created.sh` | doctor ok/connected:true；真工程 open 返回 sessionId（headless，脚本自动回收）；0 字节占位则报"[待核实]"不误判 |
| test_02 ERC/DRC 清零 | 测试1通过；工程已生成原理图+PCB；需 sessionId | `bash tests/test_02_erc_drc_clean.sh <sessionId>` | value.ok:true 才 PASS（ERC 0fatal/0error、DRC state=passed 且 0 违规且结果完整）；否则 FAIL 退出1，明细见 value.erc/drc/notes |
| test_03 制造文件导出 | 测试2通过；需 sessionId + 导出目录 | `bash tests/test_03_fab_outputs_exist.sh <sessionId> [exportDir]` | invoke value.ok:true + exports/ 下 BOM.xlsx/Netlist.net/Gerber.zip 存在且非空；文件齐全 ≠ 可打样，仍按 docs/04 人工核对 |

配套文件：`tests/erc_drc_check.js`（ERC/DRC 判定）、`tests/export_fab.js`（制造导出），由 shell 经 `invoke --code-file` 调用。sessionId 由 `lceda-pro open --path <工程.eprj3> --headless true` 获取；**勿用 origin:user 用户会话跑测试**，跑完 `session close --session <id> --destroy` 回收。V18 工程 ERC/DRC 与新会话四件导出实测见 `docs/87`（真板实物核对仍须本人）。

## 已知限制
> 详见 `docs/06`（CLI 能力边界 K1~K5）与 `docs/10`（打样前物料核对 5 项待确认）。

**工具链硬边界（docs/06 实证）**
- K1：CLI 无"自然语言→电路"生成 API（搜 AI/生成/许愿全部 total=0）；官方许愿式提示词不能在 CLI 层一次生成整板。本机嘉立创 EDA 4.1.128 实测无 GUI 内置"许愿→电路"入口（该路径已证伪作废），实际走**路线 B：CLI 逐图元生成**（Source 系列 API）＋CLI 验证。
- K2：批量放置元件超时（9 颗串行 create 触发 180s REQUEST_TIMEOUT），须每批 1~2 颗。
- K3：原理图→PCB 元件不同步（初判 importChanges 未 force 导致 PCB 元件 0、网表 components 空、DRC Netlist Error）——**已攻克**：无头会话用 `importChanges(force:true)` 强制同步后 PCB 元件 0→10、网表 components 非空、DRC 复判 passed/0（docs/32）；真板仍按 docs/04 人工核对。
- K4：PCB 源格式校验报 4 项 SCHEMA_REQUIRED（4.1.128 客户端版本格式差异，非手写引入），是否需修待现场判断。
- K5：工程落盘双路径（CLI 工作区 `Documents\LCEDA-Pro\projects\` + 用户指定目录并存）。

**设计/交付边界**
- AI 一次出不来能直接打样的板，人工核对（docs/04）不能省；ERC/DRC 清零、封装与实物一致需逐项人工确认。
- docs/10 仍待确认 5 项：底板天线 keepout 精确 mm（须导入模组 DXF）、各 LDO 候选 θJA、AMS1117 原厂册核对、90Ω 差分出处层级、最终 LDO 选型拍板；查不到不瞎编。
- 模型只是工具，核心是"怎么用 AI 驾驭设计"的工作流。
- 演示视频不要求露脸或专业剪辑，但要讲清场景、真实操作、异常处理与限制；**须本人第7周真人录制，AI 不代录/不代报名/不代打样**。

## 许可
MIT（见 LICENSE）。
