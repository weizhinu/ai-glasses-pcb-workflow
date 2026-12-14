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

## 目录说明
```
ai-glasses-pcb-workflow/
├── README.md                  # 本文件：中文README + 目标验收表 + 话题
├── LICENSE                    # MIT 许可证
├── .gitignore                 # 忽略临时/缓存/中间产物
├── docs/                      # 需求指标/器件选型/设计说明/核对清单/工作流复盘
├── prompts/                   # 许愿式提示词（比赛核心资产）
│   ├── 00_官方配置.md
│   ├── 01_练习_555呼吸灯.md
│   ├── 02_ESP32最小系统.md
│   └── 03_迭代改版模板.md
├── projects/                  # 嘉立创EDA工程（.eprj3 文件夹工程）
│   └── esp32s3_min_system/
│       └── esp32s3_min_system.eprj3/
├── tests/                     # ≥3 个可运行测试案例
│   ├── test_01_project_created.sh
│   ├── test_02_erc_drc_clean.sh
│   └── test_03_fab_outputs_exist.sh
├── exports/                   # 制造文件归档（Gerber/Drill/BOM/STEP）
└── video/                     # 演示视频脚本与简介（话题标签）
    └── README.md
```

## 目标验收表
> 状态口径：✅=已实证完成（附证据）；☐=待 12/28 真工程/GUI 许愿落地后验证，**不虚勾**。电路类 ERC/DRC 清零属现场实测项，当前仅有工具链与脚本实证，未对真工程判定。

| 验收项 | 目标 | 状态 | 证据 / 待办 |
|---|---|---|---|
| 仓库公开 | 公开仓库 + 中文 README | ✅ | `weizhinu/ai-glasses-pcb-workflow`（已 push 公开） |
| 连续 commit | 自项目启动起真实连续 | ✅ | 真实连续、持续分笔（截至 2026-12-14 核对为 22 条；此后以 `git log` 为准），非临近截止一次性上传 |
| 统一话题 | README+视频简介均含 #嘉立创EDA AI生态热身赛 | ✅ | 本 README 第3/19行、`video/简介模板.md` 完整保留 |
| 工具链测通 | doctor 连通 + 5/5 环节可用 | ✅ | `docs/07` 三家模型实测留证（14 图+6 产物）；`docs/06` §1.1 5/5 可用 |
| 物料核对 | 选型/参数逐项坐实 | ✅(部分) | `docs/10` #1~#6 官方出处坐实，5 项仍待确认逐项给查法 |
| 测试案例 | ≥3 个可运行且通过 | ✅(可运行) / ☐(真工程通过) | `tests/` 三脚本已坐实并真跑（见下节）；真工程 ERC/DRC 通过待 12/28 |
| 原理图 ERC | 0 致命错误、0 错误 | ☐ | 待 12/28 GUI 许愿生成后跑 `test_02` 判定（脚本已就绪） |
| PCB DRC | 0 错误、0 未连通飞线 | ☐ | 同上；已知卡点 K3 原理图→PCB 不同步须先解 |
| 封装与BOM一致 | 型号/引脚数逐项核对 | ☐ | 待真工程 BOM 导出后逐项核对（docs/04 清单） |
| 电平安全 | 3.3V/5V 无错接 | ☐ | 待真板核对；设计口径见 docs/02、docs/09 |
| 天线净空 | keepout 区无铺铜/走线 | ☐ | 待导入模组 DXF 坐实精确 mm（docs/10 #6）；外壳四周≥15mm 已确认 |
| 制造文件导出 | BOM/网表/Gerber 齐全非空 | ✅(工具链) / ☐(真工程) | `test_03` 真跑导出成功（网表 components:{} 空属 K3，真工程待验） |
| 演示视频 | 可正常查看，讲清过程 | ☐ | 脚本+简介模板已就绪（`video/`），视频须本人第7周真人录制，AI 不代录 |

## 测试案例
三个脚本均已从占位框架坐实为**可运行**版本（2026-12-14 TASK-014 完成），并已用练习工程在 Git Bash 真跑验证：test_01 doctor 真连通；test_03 三件制造文件真实导出判 PASS；test_02 对有 1 项 DRC 错误的练习工程如实判 FAIL（**未硬编码 PASS**）。所有命令出自 `lceda-pro doc api` 一手实证，不凭记忆编造；确切参数现场以 doc api 签名为准 [指南 §8.1]。

> 前置：装嘉立创EDA专业版 V4.1.93+（DRC 详细接口所需）、lceda-pro 加入 PATH（本机 `D:\lceda-pro\`），用 **Git Bash** 运行；先打开一个编辑器窗口（doctor connected:true 前置）。

| 测试 | 安装/前置 | 运行命令 | 预期结果 |
|---|---|---|---|
| test_01 工程可打开 | doctor 连通 + 工程非空（非 0 字节占位） | `bash tests/test_01_project_created.sh` | doctor ok/connected:true；真工程 open 返回 sessionId（headless，脚本自动回收）；0 字节占位则报"[待核实]"不误判 |
| test_02 ERC/DRC 清零 | 测试1通过；工程已生成原理图+PCB；需 sessionId | `bash tests/test_02_erc_drc_clean.sh <sessionId>` | value.ok:true 才 PASS（ERC 0fatal/0error、DRC state=passed 且 0 违规且结果完整）；否则 FAIL 退出1，明细见 value.erc/drc/notes |
| test_03 制造文件导出 | 测试2通过；需 sessionId + 导出目录 | `bash tests/test_03_fab_outputs_exist.sh <sessionId> [exportDir]` | invoke value.ok:true + exports/ 下 BOM.xlsx/Netlist.net/Gerber.zip 存在且非空；文件齐全 ≠ 可打样，仍按 docs/04 人工核对 |

配套文件：`tests/erc_drc_check.js`（ERC/DRC 判定）、`tests/export_fab.js`（制造导出），由 shell 经 `invoke --code-file` 调用。sessionId 由 `lceda-pro open --path <工程.eprj3> --headless true` 获取；**勿用 origin:user 用户会话跑测试**，跑完 `session close --session <id> --destroy` 回收。真工程 ERC/DRC=0 与导出内容完整性待 12/28 现场验证。

## 已知限制
> 详见 `docs/06`（CLI 能力边界 K1~K5）与 `docs/10`（打样前物料核对 5 项待确认）。

**工具链硬边界（docs/06 实证）**
- K1：CLI 无"自然语言→电路"生成 API（搜 AI/生成/许愿全部 total=0）；官方许愿式提示词不能在 CLI 层一次生成整板，生成需靠 GUI 内置 AI 或 AI 逐图元搭。
- K2：批量放置元件超时（9 颗串行 create 触发 180s REQUEST_TIMEOUT），须每批 1~2 颗。
- K3：原理图→PCB 元件不同步（importChanges:true 但 PCB 元件 0，网表 components 空、DRC Netlist Error）——ERC/DRC=0 的最大障碍，未解前不保证网表正确。
- K4：PCB 源格式校验报 4 项 SCHEMA_REQUIRED（4.1.128 客户端版本格式差异，非手写引入），是否需修待现场判断。
- K5：工程落盘双路径（CLI 工作区 `Documents\LCEDA-Pro\projects\` + 用户指定目录并存）。

**设计/交付边界**
- AI 一次出不来能直接打样的板，人工核对（docs/04）不能省；ERC/DRC 清零、封装与实物一致需逐项人工确认。
- docs/10 仍待确认 5 项：底板天线 keepout 精确 mm（须导入模组 DXF）、各 LDO 候选 θJA、AMS1117 原厂册核对、90Ω 差分出处层级、最终 LDO 选型拍板；查不到不瞎编。
- 模型只是工具，核心是"怎么用 AI 驾驭设计"的工作流。
- 演示视频不要求露脸或专业剪辑，但要讲清场景、真实操作、异常处理与限制；**须本人第7周真人录制，AI 不代录/不代报名/不代打样**。

## 许可
MIT（见 LICENSE）。
