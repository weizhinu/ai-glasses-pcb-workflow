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
| 验收项 | 目标 | 状态 |
|---|---|---|
| 原理图 ERC | 0 致命错误、0 错误 | ☐ |
| PCB DRC | 0 错误、0 未连通飞线 | ☐ |
| 封装与BOM一致 | 型号/引脚数逐项核对 | ☐ |
| 电平安全 | 3.3V/5V 无错接 | ☐ |
| 天线净空 | keepout 区无铺铜/走线 | ☐ |
| 测试案例 | ≥3 个可运行且通过 | ☐ |
| 连续commit | 自项目启动起真实连续 | ☐ |
| 演示视频 | 可正常查看，讲清过程 | ☐ |
| 统一话题 | README+视频简介均含 #嘉立创EDA AI生态热身赛 | ☐ |

## 测试案例
见 `tests/` 目录；每个含成立条件、运行命令、预期结果。具体 invoke API 落地时按 `lceda-pro doc api` 查询填写，不凭记忆编造。

## 已知限制
- AI 一次出不来能直接打样的板，人工核对（docs/04）不能省。
- ERC/DRC 清零、封装与实物一致需逐项人工确认。
- 模型只是工具，核心是"怎么用 AI 驾驭设计"的工作流。
- 演示视频不要求露脸或专业剪辑，但要讲清场景、真实操作、异常处理与限制。

## 许可
MIT（见 LICENSE）。
