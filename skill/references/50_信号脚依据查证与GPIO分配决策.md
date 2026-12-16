> 【权威源】本副本逐字复制自本仓库 `docs/48_信号脚依据查证与GPIO分配决策.md`（用户问「依据从哪来」决策产物，源 commit=待提交）。冲突以仓库 git 历史为准；账户名已脱敏为 `<用户名>`。
> 【生成】2026-12-16 用三层依据法实地查证 ESP32-S3-WROOM-1-N8R8 GPIO 约束 + 19 器件信号需求 + 成熟参考设计，产出可执行的 GPIO 分配决策表；新增 K20~K23；7 项待确认如实标注。

# docs/48 —— 信号脚依据查证与 GPIO 分配决策（用户问「依据从哪来、怎么定」）

- 生成：2026-12-16，主窗口以 MCU 硬件专家身份实地查证 + 决策，产物为本决策表（连线执行另计）。
- 载体：`projects/ai_glasses_mainboard/AIGlasses_v2.eprj3`（19 器件 AI 眼镜成品板）。
- 触发：用户「我不懂怎么给你依据。有什么办法你能查询到，并找到依据，然后做出决定呢？」——即把提供依据的责任从用户转到 AI，要求 AI 自主查证并决策。
- 红线：只写有出处的依据；查不到的标「待确认 + 查法」，不臆造；不把「决策已定」写成「已连线/可打样」；打样签字/下单/付款由用户本人完成。

---

## 0. 先给结论：依据不需要用户给，AI 自己查得到

用户「不懂提供依据」是正常的——硬件依据本来就不该由需求方凭记忆给，而是从**权威资料**里查。本轮实测：不靠用户一句输入，纯靠公开权威资料，30 分钟内把这块板 19 个器件全部信号脚的依据查齐并做出一版可执行的 GPIO 分配决策。方法见第 1 节，查到的依据见第 2~4 节，决策见第 5 节，查不到的见第 6 节。

### 一个必须先纠正的事实

TASK-064 记录写「ERC CHECKFLOATPIN 5 组信号脚未坐实」。本轮实地读 `_pins_out.json` 发现：**5 组只是 ERC 规则覆盖到的数量，实际全板信号网络几乎全空**——U1（41 脚）除 GND/+3V3/EN 外 36 个 IO 全悬空，U2/U3/U4/U5/J1/J2/J3/MK1/LCD1/SW1/D1 的**每一根信号脚都没接网标**。所以这不是「补 5 根线」，而是「完成整块板的信号网络设计」。不澄清这一点会严重低估工作量（新坑 K23）。

---

## 1. 方法论：依据三层法（这次就是这么定的）

| 层 | 依据类型 | 回答的问题 | 来源 | 确定度 | 决策动作 |
|---|---|---|---|---|---|
| 第一层 | 芯片硬约束 | 哪些 GPIO **绝对不能用** | 芯片原厂 datasheet / IDF 官方文档 | 唯一解、硬 | 直接排除，无商量 |
| 第二层 | 外设信号需求 | 每个外设**必须要哪些信号** | 模块规格书 / 本项目符号引脚定义 | 唯一解、硬 | 逐脚列出，缺一不可 |
| 第三层 | 成熟参考设计 | 具体把信号接到**哪个 GPIO** | 官方开发板 / 模组厂参考设计 / 成熟开源项目 | 多解、软 | 选一组不冲突的合法分配 |

**核心洞察**：第一、二层是硬约束（答案唯一），第三层是软选择（ESP32-S3 有 GPIO 矩阵，多数信号可任意映射，存在多个合法解）。所以 Ai 能自主决策的流程是——①用第一层排除不可用脚 → ②用第二层列出每个外设必需的信号 → ③从剩余合法脚里挑一组互不冲突的分配 → ④把查不到的（符号无定义/BOM 缺件）标「待确认」，绝不脑补。这就是「找到依据并做出决定」的完整闭环。

---

## 2. 第一层依据：ESP32-S3-WROOM-1-N8R8 GPIO 可用性（硬约束）

模组 = 8MB Flash(Quad) + **8MB PSRAM(Octal)**（报名口径，docs/10 `#1`、BOM U1 料号 C2913201）。据此查乐鑫官方文档：

| GPIO | 状态 | 原因 | 出处 |
|---|---|---|---|
| 0 / 3 / 45 / 46 | 禁用（启动敏感） | strapping 脚，上电电平决定启动模式；46 还是 input-only 不能输出 | 乐鑫 IDF《GPIO & RTC GPIO》备注；芯片册 Table3-1/3-3 |
| 26~32 | 禁用 | SPI0/1 接 Flash/PSRAM，模组内部占用 | 同上；硬件设计指南 |
| **33~37** | **禁用（易踩坑）** | **R8 = Octal PSRAM，占用 GPIO33~37（SPIIO4~7 + SPIDQS）** | 乐鑫 IDF 原话「on ESP32-S3R8/R8V, GPIO33~37 also not recommended for other uses」；硬件设计指南 PSRAM 对照表 |
| 19 / 20 | 保留 | USB-Serial-JTAG 默认占用（本板虽有 CH340C 走 UART 下载，但保留原生 USB 下载/调试能力） | 同上 |
| 43 / 44 | 保留给 UART0 | CH340C 下载串口要用 U0TXD/U0RXD | 同上；docs/09 下载调试口径 |
| 1,2,4~18,21,38~42,47,48 | **可用** | 普通 GPIO（38~42 默认 JTAG，本板用 UART 下载，可让作 GPIO） | 由上排除法得出 |

- 出处 URL（公开权威，可复核）：
  - https://docs.espressif.com/projects/esp-idf/en/v5.3/esp32s3/api-reference/peripherals/gpio.html
  - https://documentation.espressif.com/projects/esp-hardware-design-guidelines/zh_CN/latest/esp32s3/schematic-checklist.html
- **新坑 K20**：原理图符号 U1 画出了 IO35/36/37（pin28/29/30），看着像可用 IO，但 N8R8 的 Octal PSRAM 已占用它们——**只看符号会踩坑，必须结合模组型号判断**。

---

## 3. 第二层依据：各外设必需信号（逐脚，以本项目符号为准）

器件身份由 BOM `Manufacturer Part` 坐实（TASK-064 已核）。逐个读 `sch/Schematic2/P1.esch2` 符号引脚定义：

| 器件 | 符号脚位与信号 | 必需的 MCU 信号 | 出处 |
|---|---|---|---|
| J2 OV2640（18P） | 1=3.3V,2=SIOC,3=VSYNK,4=PCLK,5=D9,6=D7,7=D5,8=D3,9=RET,10=PWON,11=D2,12=D4,13=D6,14=D8,15=XCLK,16=HREF,17=SIOD,18=GND | SCCB×2(SIOC/SIOD) + 同步×3(VSYNC/HREF/PCLK) + XCLK×1 + 并口数据×8(D2~D9) + RET/PWON×2 | 本项目符号；模块规格书 https://www.schematik.io/parts/ov2640-camera-board |
| MK1 INMP441（9P） | 1=SCK,2=SD,3=WS,4=L/R,5=GND,6=GND,7=VDD,8=CHIPEN,9=GND | I2S×3(SCK/WS/SD) + L/R 接 GND 选左声道 + CHIPEN 使能 | 本项目符号；INMP441 接线通例（多开源项目一致） |
| LCD1 OLED-6PIN（6P） | 符号引脚 1~6 **无名** | I2C×2(SCL/SDA) + 电源地；6 脚具体定义待确认 | 本项目符号；SSD1306 0.96" 多为 I2C 地址 0x3C，https://www.schematik.io/parts/ssd1306-oled |
| U2 CH340C（16P） | 1=GND,2=TXD,3=RXD,4=V3,5=D+,6=D-,7=NC,8=OUT#,9=CTS#,10=DSR#,11=RI#,12=DCD#,13=DTR#,14=RTS#,15=R232,16=VCC | UART0×2(TXD/RXD) + USB D± + V3 退耦；MODEM 脚悬空 | 本项目符号；CH340C pinout https://chirayilscitech.com/pinouts/ch340c；典型电路 V3 在 5V 供电时接 100nF 到 GND |
| J1 Type-C（16P） | VBUS/GND/CC1/CC2/DP1/DN1/DP2/DN2/SBU | CC1、CC2 各 5.1k 下拉到 GND（受电 sink）；DP/DN 接 CH340C | 本项目符号；USB Type-C sink 下拉电阻规范 |
| U3 TP4056 / U4 DW01 / U5 AMS1117 | 电源链路 | 充电状态脚 CHRG/STDBY 可选接 LED；其余按典型应用（PROG/采样电阻/MOS，BOM 已含部分） | 本项目符号；docs/10 电源树 |
| SW1（4P）/ D1（2P） | 符号无功能标注 | 用途待确认 | 本项目符号 |

- **新坑 K21**：本项目 OV2640 符号脚序（1=3.3V,2=SIOC,3=VSYNK…18=GND）与网上通用 18P OV2640 模块（1=3.3V,2=GND,3=SIOC,4=SIOD…）**不一致**——照搬网上接线图会错位。必须以本项目符号/实物丝印为准（S1 库符号差异的升级版）。

---

## 4. 第三层依据：成熟参考设计（选脚的借鉴）

摄像头 DVP 并口 + I2S 麦克风是本项目最吃 GPIO 的两块，直接借鉴验证过的成熟 pin map，全部落在第 2 节可用池内：

- 摄像头（参考 ESP32-S3-CAM / `CAMERA_MODEL_ESP32S3_EYE` 官方例程脚位，实测来源 https://www.phippselectronics.com/support/esp32-s3-cam-ov2640-2mp-wifi-camera-development-board-users-guide）：XCLK=15, SIOD=4, SIOC=5, VSYNC=6, HREF=7, PCLK=13, Y2~Y9=11,9,8,10,12,18,17,16。
- I2S 麦克风（参考多开源项目一致接法）：SCK/WS/SD 任选三个可用 GPIO，L/R 接 GND 选左声道。
- I2C 复用：摄像头 SCCB 与 OLED I2C 可共用一组 SCL/SDA（地址不同：OV2640 0x30，SSD1306 0x3C），省 2 根 GPIO。

---

## 5. 决策：完整 GPIO 分配表（推荐方案，可执行）

> 性质=「有依据的可行方案」，非唯一解；执行前按第 6 节待确认项逐条核对。网络名建议按信号命名，便于网表核对。

### 5.1 摄像头 J2（DVP 并口，借用 EYE 成熟脚位）

| J2 脚 | 信号 | 接 U1 GPIO | 网络名建议 |
|---|---|---|---|
| 1 / 18 | 3.3V / GND | 电源 | +3V3 / GND（已连） |
| 2 | SIOC | GPIO5 | CAM_SCL |
| 17 | SIOD | GPIO4 | CAM_SDA |
| 3 | VSYNK | GPIO6 | CAM_VSYNC |
| 16 | HREF | GPIO7 | CAM_HREF |
| 4 | PCLK | GPIO13 | CAM_PCLK |
| 15 | XCLK | GPIO15 | CAM_XCLK |
| 11 / 8 / 12 / 7 / 13 / 6 / 14 / 5 | D2/D3/D4/D5/D6/D7/D8/D9 | 11/9/8/10/12/17/18/16 | CAM_D2..D9 |
| 9 | RET | GPIO14 | CAM_RESET（模块内已有 RC 上拉复位，可不接；留 GPIO 便于软复位） |
| 10 | PWON | 接 GND | 模块内 R7 已拉低、PWDN 高有效，接 GND 保持常开，省 1 GPIO |

### 5.2 麦克风 MK1（I2S）

| MK1 脚 | 信号 | 接 U1 GPIO / 电源 |
|---|---|---|
| 1 | SCK | GPIO47（I2S_BCLK） |
| 3 | WS | GPIO48（I2S_LRCK） |
| 2 | SD | GPIO21（I2S_DOUT） |
| 4 | L/R | GND（选左声道） |
| 8 | CHIPEN | +3V3（常使能） |
| 5/6/9 / 7 | GND / VDD | GND / +3V3（已连） |

### 5.3 OLED LCD1（I2C，与 SCCB 共用总线）

- SCL → GPIO5（同 CAM_SCL）、SDA → GPIO4（同 CAM_SDA）、VCC → +3V3、GND → GND。
- **6 脚具体顺序待确认**（符号无名）；有资料警告部分 0.96" OLED 是 VCC 在 pin1、GND 在 pin2，接反会烧屏——实物丝印/规格书核实后再连电源脚。

### 5.4 USB 串口与 Type-C

- U2 TXD(pin2) → U1 RXD0(pin36/GPIO44)；U2 RXD(pin3) → U1 TXD0(pin37/GPIO43)。
- U2 D+(pin5)/D-(pin6) → J1 DP/DN；U2 V3(pin4) → 100nF → GND；U2 pin7~15 悬空。
- J1 CC1(A5)/CC2(B5) → 各 5.1k → GND；SBU1/SBU2 悬空；VBUS/GND 已连 +5V/GND。

### 5.5 GPIO 占用统计

用脚：4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,21,47,48（信号 18 根）+ 43/44（UART 下载）+ 0（BOOT 按键，可选）。全部落在可用池，无冲突；38~42 未占用（保留 JTAG 调试余量）。

---

## 6. 待确认清单（查不到就标出来，不臆造）

| # | 待确认项 | 为什么要确认 | 查法 |
|---|---|---|---|
| 1 | LCD1 OLED-6PIN 6 脚具体定义 | 符号无名；VCC/GND 接反会烧屏 | 查料号 C9900007737 实物规格书/丝印 |
| 2 | J1 CC1/CC2 的 5.1k 下拉电阻 | sink 受电必需，BOM 未见此料 | 核对 BOM/原理图，缺则补料 |
| 3 | U2 V3 的 100nF 退耦电容 | 5V 供电时 V3 必需，BOM 中 C1/C2 已占 +3V3，疑似缺料 | 核对 BOM，缺则补料（新坑 K22） |
| 4 | OV2640 符号与实物丝印一致性 | 符号脚序与通用模块不同（K21） | 拿实物板对照符号逐脚核 |
| 5 | SW1 用途（BOOT/复位/功能键） | 符号无标注 | 问用户产品定义；默认可接 GPIO0 作 BOOT |
| 6 | D1 用途（防反接/指示） | 符号无标注 | 查原理图网络归属 |
| 7 | ERC「5 组浮脚」口径 | 实际全板信号网络几乎全空，5 组只是规则覆盖数（K23） | 按本决策表重建全部信号网络后复跑 ERC |

---

## 7. 下一步（决策 → 落地）

1. 先清第 6 节 7 项待确认（尤其 1/2/3 涉及补料和烧屏风险）。
2. 按第 5 节表在 `Schematic2/P1.esch2` 逐脚绑网标（复用 TASK-064 的 `addNetLabel` 精确坐标法），再 `importChanges(undefined,true)` 同步 PCB。
3. 重跑 ERC strict / DRC，按实际结果如实判，不虚勾可打样。
4. 每遇新坑按 §13 六步反哺 skill（本轮已先反哺 K20~K23，见下）。

---

## 8. 本轮反哺（§13 六步）

- 权威源：本文件 `docs/48`。
- 内嵌副本：`skill/references/50_信号脚依据查证与GPIO分配决策.md`（逐字一致 + 锚点块）。
- SKILL.md：开场门禁加「依据三层法」、证据链与参考文件加 50 指针、新增坑 K20~K23，版本 1.4.0 → 1.5.0。
- 来源清单：`references/00_来源与版本清单.md` 加 v1.5.0 段。
- 闸门复验：引用计数、脚本语法、脱敏零残留（见当轮工作日志）。
- 提交：按 §8 放权，复核报名硬指标后 commit+push。

> 新增坑：**K20** R8 的 Octal PSRAM 占 GPIO33~37（符号有脚也不可用）；**K21** OV2640 符号脚序与通用模块不同，禁照搬网上接线图；**K22** Type-C CC 下拉 5.1k×2 与 CH340C V3 退耦 100nF 易在 BOM 漏料；**K23** ERC 报 5 组浮脚 ≠ 只有 5 组悬空，实际全板信号网几乎全空，勿低估工作量。
