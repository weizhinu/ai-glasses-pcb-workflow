---
name: wish-hardware-workflow
display_name: 许愿式硬件开发工作流
display_name_en: Wish-driven Hardware Development Workflow
description: '装上即可用一句话驱动「许愿式硬件开发工作流」——把一句目标板的构想，走完构想→拆指标→查官方册选型→CLI 逐图元生成→ERC/DRC 核对→增量改版→闭环复验→制造文件导出八个阶段，产出可核对的嘉立创 EDA 工程、BOM/网表/Gerber 与逐条带出处的实录。当用户说「用许愿式工作流做一块 XX 板」「按项目工作流改版 XX 工程」「一句话生成最小系统并验收」「跑一遍硬件开发工作流」「按工作流给这个工程加预留并导出 Gerber」，或要把 ESP32/555 等 MCU 最小系统从构想推到可核对交付时，加载本技能。适用于嘉立创 EDA 专业版 + lceda-pro CLI 环境；不替用户本人登录、下单打样、付款、录视频或提交赛事。'
description_zh: '一句话驱动可复现的硬件开发工作流：构想→拆指标→查官方册选型→CLI 逐图元生成→ERC/DRC 核对→增量改版→闭环复验→制造文件导出，产出嘉立创 EDA 工程与 BOM/网表/Gerber 及逐条带出处的实录。适用于嘉立创 EDA 专业版 + lceda-pro CLI 环境；不替用户本人登录、下单打样、付款、录视频或提交赛事。'
description_en: "Drive a reproducible hardware development workflow from one sentence: concept, metric breakdown, datasheet-based part selection, CLI primitive-by-primitive generation, ERC/DRC checks, incremental revision, closed-loop verification, and fabrication export. Produces LCEDA EDA projects with BOM, netlist, Gerber, and source-cited records. Requires LCEDA EDA Pro and lceda-pro CLI."
version: 2.10.4
author: AI画PCB 项目
category: coding
allowed-tools: Read, Write, Edit, Bash, Glob
agent_created: true
---

# 许愿式硬件开发工作流（Wish-driven Hardware Development Workflow）

> 这是「AI画PCB」项目的**可加载工作流本体**（赛事 AI Agent 赛道作品）。装上本 Skill 后，用一句话即可驱动八阶段硬件开发流程。
> 作品本体=工作流，载体=AI 眼镜主控板（ESP32-S3）；本 Skill 不绑定具体板，555/ESP32/其它 MCU 工程同 workflow。
> **口径权威**：本文件只写"怎么做"，具体参数/出处/卡点的正文已**内嵌**在 `references/` 中（28 份：24 docs + 4 prompts 逐字复制，脱离本仓库亦可独立使用），每份开头标注权威源路径与源 commit（在仓库内可按 git 历史核验原文）；所有数值均来自仓库实证，不在本 Skill 另造数值。
> **赛事实证**：本包附四条审核整改证据链（可加载入口 / 跨板实证 / 网表差异 / 独立复现），见文末「赛事实证与证据链」。
> **目录名口径（消歧义）**：frontmatter `name: wish-hardware-workflow` 是**技能唯一标识**，也是安装后的目录名（`~/.workbuddy/skills/wish-hardware-workflow/`）；仓库内源目录叫 `skill/` 只是提交时的组织命名（README 目录树与安装说明均已写明这一映射）。两者指向同一包、非两个技能；评委 clone 后按 `安装说明.md` 复制即自动对齐。

## 触发说法（独立执行入口）

装上本 Skill 后，以下任一说法即可触发（这些就是审核意见要的"独立执行入口"）：

- 「用许愿式工作流做一块 ESP32-S3 最小系统」
- 「按项目工作流改版 XX 工程，加测试点并导出 Gerber」
- 「一句话生成最小系统并验收」
- 「跑一遍硬件开发工作流，板子路径是 XX」
- 「按工作流给这个工程做增量改版 / 复验 / 出 BOM」

触发后：先按「开场门禁」自检，再按八阶段顺序推进；每阶段产出留证据，不跳级、不伪造。

## 开场门禁（每次触发必做，不满足就停）

1. **环境**：CLI 默认 `D:\lceda-pro\lceda-pro.exe`（可用环境变量 `LCEDA_CLI` 覆盖，CLI 未进 PATH）；先跑 `doctor`，`connected:true`+`versionMatch:true` 必真才继续；`resultChannel:null` 时降级为警告不拦截（实测该字段会波动、不影响 open/invoke 导出，见 `scripts/run_workflow.sh`）。
2. **会话纪律**：自己开的会话用 `--headless`，结束时 `session close --session <id> --destroy` 回收；**绝不碰 `origin:user` 的用户会话**（见 `references/06` §1.1）。
3. **先查后动**：任何 API 用 `doc api --class-name <类> --method-name <方法>` 实查签名，不凭记忆猜参数；`invoke` 顶层 `ok:true` 只代表 JS 跑完，业务结论看 `value` + 磁盘产物。**⚠️`eda.*` 返回结构不统一**（K7）：`lib_Device.search`/`dmt_Project.createProject`/`dmt_Board.createBoard` **直返业务值**（无 `ok` 字段），而 `sch_SourcePrimitiveComponent.get`/`waitForPersistReady` 返回 `{ok,value}` 包装——凭 `r.ok` 统一判断会把成功误判为失败；逐个按实测结构取值。
4. **会话 ID 实测**（K8）：`open --path` 每次生成**新 sessionId**，传 `--session` 不生效；必须取返回的 `sessionId` 供后续 invoke。`createProject` 自带 Board1，`createBoard()` 再加 Board2；同会话多次叠加会报"原理图名称不唯一"（K9），放件前从 `getCurrentProjectInfo` 动态取 Schematic 名、并选对目标 PCB。
5. **库名不可信**（K10）：`lib_Device.search` 结果须读属性/封装核对——实测 `5003测试点` 不存在（真名 `5009`）、`SSD1306-330MT` 实为电感（真 OLED 是 `OLED-6PIN`）。只看名字会放错件。
6. **依据三层法（信号脚/引脚分配必用，见 `references/50.md`）**：用户不懂提供依据时，依据不由用户给，而是 AI 自己查——①第一层芯片硬约束（原厂 datasheet/IDF 文档，唯一解：哪些 GPIO 禁用，如 strapping、flash/PSRAM 占用、R8 的 Octal PSRAM 占 GPIO33~37）；②第二层外设信号需求（模块规格书/工程符号引脚定义，唯一解：每个外设必须要哪些信号）；③第三层成熟参考设计（官方开发板/模组厂参考 pin map，多解：任选一组不冲突的合法分配）。硬约束直接排除、外设需求逐脚列、参考设计选一组、查不到的标「待确认+查法」绝不脑补。禁止照搬网上接线图（库符号脚序可能与通用模块不同，K21）。**待确认项也由 AI 自主决断（见 `references/51.md`）**：用户已全权授权专业判断，查得到的按权威资料定、规范硬要求直接补料、查不到的按「保守+不臆造」处理（如无标注信号二极管留空+注释，K26），不把「待确认」退给用户拍板；仅「必须看实物/本人签字下单付款」的物理动作留给人。
7. **同脚位数要核对信号线数**（K24）：6 针 SSD1306 OLED 是 4 线（SCL/SDA/RST/D/C，7 针版 CS 内部接地），不是 2 线 I2C；按「针数=信号数」想当然会漏 RST/D-C。供电模式决定退耦接法（K25）：CH340C 5V 供电 V3 接 100nF、3.3V 供电 V3 直连 VCC，且这类小电容/下拉电阻易在 BOM 漏料，须逐一核。
8. **防复发速查（每次开工前扫一遍，见 `references/52.md`）**：K1~K110+S1（K58~K69 于 v2.7.0、K70~K74 于 v2.8.0、K75~K80 于 v2.9.0、K81~K82 于 v2.9.1、K83~K86 于 v2.9.2、K87~K93 于 v2.9.3、K94~K97 于 v2.9.4、K98~K104 于 v2.10.0、K105 于 v2.10.1、K106 于 v2.10.2、K107 于 v2.10.3、K108~K110 于 v2.10.4 补录）已按六类错误模式归纳成可勾选检查项——猜 API 先 `doc api` 实查（K3/K11~K13）、看表面别下结论（K7/K23/K10）、引脚禁照搬网图（K20/K21/K24/K25/S1）、批量操作每批1~2颗+逐条复查（K2/K9/K17/K19）、小件逐一核 BOM（K22/K26）、会话卫生（K5/K8）、异步就绪 waitForReady 要重试6次且每次间 `await sleep(1500)`（K27/K28，否则空列表假 FAIL）。每遇新坑必须提炼成可勾选的防复发动作写回台账+本节，不只"知道了"。skill 稳定/用户定稿前须走一次**精炼闸门**（去重重组→重写简洁版→跑通 run_workflow.sh+test_01/02/03→通则替换旧版留归档），连线/反哺期不提前精炼。
9. **信号网落地连线（见 `references/53.md`）**：按 docs/48+49 决策表逐脚绑网标时——①**U1 符号 pinNumber≠GPIO 名**（IO15=pin8、RXD0=pin36…），必须按 `pinName` 动态查 `pins[].x/y`，禁按 pin 号当 GPIO 号硬连（K30）；②**补料位号先读工程现状**再编（docs/49 说补 C3 但工程 C3 已被 10uF 占用→改用 C4，K31）；③`sch_SourcePrimitiveComponent.add` 的 `Device/Symbol/Footprint` 禁经 properties 覆盖（内部维护），放同料用库标准 `name`（K32）；④**PCB 同步用 `pcb_Document.importChanges(undefined,true)`**（`sch_Document` 单参返 false，K33）；⑤ERC/PCB 图元查询前先 `activateDocument` 目标页/板，切页后 PCB getAll 会返空（K34）；⑥密集长跨距信号网 `autoRouting` 常 0/N 失败、手工直线引入 Safe Spacing，须先缩器件跨距再布线，DRC 未清零就如实判不可打样（K35）；⑦**禁用 shell/python 生成含引号 JS**（双引号被吃成正则 `/…/` 致调用全失败），用 Write 工具直接写脚本（K36）。
10. **信号网布线与 DRC 清零（见 `references/54.md`）**：①**先确认所有器件在板框内**再布线——补料器件易落在框外（TASK-065 的 C4/R1/R2 在 y≈-8200、跨距 6000mil），用 `pcb_PrimitiveComponent.modify(id,{x,y})` 网格搜索安全落点（避开所有 pad/线/过孔、距关联目标 pad ~70mil）移入框内，验证旧线/过孔未断（K41）；②**布线净空必须按层判断**——顶层走线只与同层 layer1 线冲突，layer2 的 GND 横线不构成顶层障碍，TH pad（layer12）顶/底均可见可从顶层直连；误把 layer2 当顶层障碍会把大量网误判不可布（本单由此翻案：19/24 网可顶层直连、2054mil 长距直线也安全，推翻 K35"长跨距不可布"的旧结论，K39）；③`pcb_PrimitiveLine.getAll(layer)` 传层参数返 0，不带参数才返全部（K38）；④`autoRouting` 累计 3 次 0/N 即按 §5 停止转手工 `pcb_PrimitiveLine.create(net,1,sx,sy,ex,ey,8)`；⑤`beginCommandGroup()` 须传非空 groupId 否则 commit 报 INVALID_PARAM（线仍落盘，K37）；⑥多 PCB 工程导出三件须先激活目标板 PCB2（`pcbs[0]` 常是空板 PCB1、网表 847B 空，K40）；⑦DRC 未清零就如实判不可打样、逐条列残留网络，不放宽断言。
11. **旧工程「元件入框」前先核实整板板框是否存在（见 `references/55.md`）**：①早期 CLI 生成工程（esp32 最小系统 / 555 练习板）**可能没有整板板框图元**，layer48 上的小矩形是封装 courtyard 不是板框——**开工先查框**：文件级查 `pcb/PCB2.epcb2` 的 `POUR` type 记录与 `path:["R",...]` 整板矩形（AI 眼镜板的框是 `layerId:11 ["R",-180,-4000,4560,3950]`），API 级查 `pcb_PrimitivePour.getAll()`；②反证判据：若器件焊盘跨度 > 所谓"板框"内尺寸（555 的 U1 y 跨 217.9mil > "框"内高 153.5mil）则该矩形绝非板框（K42）；③无框则如实判「入框前提不成立」，**不臆造板框、不把 courtyard 当板框、不改早期实证工程原始状态**（证据链一致性），补板框须窗口零另决策；④单文件 eprj3 新会话首次 `dmt_Pcb.getAllPcbsInfo()` 可能返空（K29 症状），先 `dmt_Project.getCurrentProjectInfo()` 预热再取（K43）。
12. **跨会话续作与布线落盘（见 `references/56.md`）**：①**跨会话续作前必须重开独立会话核磁盘真实 lineCount/DRC**，不盲信上一单成果报告的瞬时 DRC——上单 TASK-066 声称 106 线/DRC 25，实测磁盘仅 80 线/DRC 72（布线未 save、会话销毁即丢失，K46）；②**布线/图元修改后必须显式 `pcb_Document.save()`** 才落盘，否则 destroy 后全丢、瞬时 DRC 是假象；每批布线末尾固定 save + 重开会话复核（K44）；③**密集并行总线（≥10 条同扇出区，如 CAM DVP 并口）禁一次性顶层直线全布**——会在扇出区 Track↔Track 交叉、copperThickness 暴涨（本单批量 17 条 DRC 72→176），须逐条布+每条即时 `checkDetailed`，铜厚增量≥2 立即 delete 回退换策略（折线错开扇出/换层/重布电源地），本单逐条仅 2 条安全（K45）；④DRC 未清零如实判不可打样，不放宽断言；⑤**headless 会话 `create/delete` 图元会经双向同步自动落盘**（不依赖显式 save，K49）——测试性增删必须 `delete`+`save`+**重开会话复核 lineCount**，否则残留污染工程（本单 CAM_D2 测试残留 86线/DRC72 → 清理回 85/69）；⑥**电源地横线封锁可用 DRC 违规坐标反证**（违规点精确落在 +3V3 y-1750/+5V y-1100 横线上，见 `references/58.md`），但密集并口 pad 50mil 间距下改线宽 4~8mil 均 +4 铜厚（路径撞 pad、与线宽无关），2 层板 CLI 逐图元下 DRC=0 不可达，须重排布局/4层板/埋盲孔（高风险、另决策），如实判不可打样。
13. **红线**：不 git 写（本项目已放权，按 AGENTS §8 复核报名规则后 commit+push；其它场景须单次授权）；不替用户本人登录、报名、下单打样、付款、录视频、提交赛事；不编造参数/引脚/"已验证"结论；测试如实判 PASS/FAIL，不硬编码通过。

14. **ERC 悬空脚坐实与 NC 落盘双链路（见 `references/59.md`）**：①任务书「CHECKFLOATPIN N」的 N 是**组数不是脚数**——实测 3 组实为 72 脚，须先导出全部位号.引脚号再分治，不按字面脚数干（K46 同类）；②逐脚按 docs/48+49 硬约束分三类——**A 明确有意悬空**（符号标 NC/未用 MODEM 脚/SBU/有意留空）才标 NC、**B 应接线**（有依据但需布线，不因 DRC 瓶颈在原理图层臆造 NC）、**C 待确认**（查不到标「待确认+原因+查法」不臆造）；**strapping（GPIO0/3/45/46）、USB（19/20）、UART0（43/44）、Octal-PSRAM（26~37）绝不乱标 NC**；③`setNoConnect` 后**落盘与画布是两条独立链路**——`waitForAllDocsConsistent` 只更新画布、`waitForPersistReady` 才写盘，`ok:true` 不等于落盘（TASK-051 标 NC 但 ERC 仍报的根因）；必须四步：`setNoConnect`+双 wait+**关会话重开复核 ERC 计数**（K50）；④ERC 悬空未清零如实判不可打样、不放宽。
15. **可打样终验逐项核 + ERC 违规组数≠脚数（见 `references/60.md`）**：①终验按六判据逐项给 CLI/磁盘证据——DRC=0、ERC fatal/error=0 且悬空坐实、网表 components 非空且原理图↔PCB 同步、引脚级坐实、器件全在板框内、BOM/网表/Gerber 三件齐；**全绿才判可打样，缺项如实判「可人工核对·不可打样」、逐条列残留、不放宽**（K51 前置）；②**`sch_Drc.check(true,false,true)` 详细数组的 `byRule[rule]` 计数是「违规组数」，不是脚数也不是 warning 数**——`CHECKFLOATPIN:2` 实为 2 组共 43 脚（展开各违规的 `primitives[]` 得 30+13），终验/坐实类任务必须展开 primitives 数真实悬空脚数，禁拿 byRule 数字当脚数（K51，TASK-070「3=组数」坑另一面）；③器件在框内核法=文件级解析 COMPONENT 段 `x/y` + ATTR 段 `key":"Designator"` 按 parentId 配对，板框取 layerId=11 的 `path:["R",...]`；④终验自建 headless 只读、destroy 回收、不碰用户会话、不 git 写/不下单。
16. **原理图 ERC 悬空清零与"接线/标 NC 两层分治"（见 `references/62.md`）**：①**原理图绑网标（电气连接声明）与 PCB 布线（DRC）是两个独立层**——B 类"应接线"脚不能因 PCB DRC 瓶颈拖着不连、也不能靠标 NC 掩盖，按依据该接就接（K55）；②逐脚四分类：有依据的真信号（如 CH340C D±→Type-C DP/DN）**绑 `addNetLabel` 真接线**、占位/预留脚（第4周扩展未设计的 TP4056/DW01、无用途排针、机械固定脚、电源域未定的退耦另一端）**标 NC+注释**，充电等无外围件支撑的回路**绝不臆造**；③**Type-C 16P 的 DP1/DP2(A6/B6)、DN1/DN2(A7/B7) 正反插两对都要接同一网**（只接 A 侧则反插失效），pin1/2/3/4 是机械屏蔽固定脚非信号（K56）；④`addNetLabel`/`setNoConnect` 用实测引脚坐标/pinId（K30），完成后双 wait + **关会话重开复核 ERC CHECKFLOATPIN 消失**；⑤原理图改动后必须 `pcb_Document.importChanges(undefined,true)` 同步 PCB，否则网表↔PCB 脱节；同步后新增的 No Connection 是如实显性化，须记入 DRC 变化、不放宽断言（K57）。
17. **最小系统板补全与 60×45mm 板框（见 `references/63.md`）**：①旧工程「只放件未连线」优先**不重画·定点补全**——先 dump 器件/引脚/网表逐项核（K64：先判 CLI 输出 JSON 结构，parts 是数组非映射，按位号重建索引），按位号+脚号查表一次补 67 网标/46 NC、增 9 件删空占位，双 wait + 重开会话复核；②**板框规划**：≤10×10cm 免费口径下取 60×45mm（宽=左缘接口/电源列 + U1 宽 18mm + 右缘 J2 + 四角 M2 孔；高=U1 25.5mm + 上下测试点/按键/去耦带），2 层板不变；建框 `pcb_MathPolygon.createPolygon(['R',x0,y0,x1,y1,0,0])`→`pcb_PrimitivePolyline.create('',11,poly,10,false)`（layer 11、lineWidth 10）；③**布局禁按器件中心点**——`pcb_PrimitiveComponent.getAll().pads` 无坐标（K65），须解析磁盘 `.epcb2` FOOTPRINT/PAD 记录算焊盘 bbox，核「框内 + 相邻≥0.7mm」（K66），以 DRC 零 Safe Spacing 为证；④四脚轻触开关信号与 GND 必须分接不同常通组（1 与 3）、2/4 标 NC（K67）；⑤ERC 电气清零按规则分流：`OBJECTOUTSIDESHEET` 是图框外几何警告非电气错误（K68），如实写「电气清零」不写「ERC=0」；⑥UART 等交叉连接按网表「同网=相连」核对、禁按网名直觉判接反（K69）；⑦未布线（DRC 全 No Connection）+ exports 未导 = 如实判「可人工核对·不可打样」，不虚勾。
18. **四层板栅格布线与打样图导出（见 `references/65.md`）**：①**布线前先清场再重排**——`pcb_Layer.setTheNumberOfCopperLayers(4)`、`pcb_PrimitivePolyline.modify` 缩框（`["R",0,0,3900,3900,0,0]`）、删旧线/孔/未灌铜 pour、按焊盘 bbox 重排 23 颗（`pcb_PrimitiveComponent.modify{ x,y,rotation }`）、删旧位孤儿焊盘（本轮 pads 175→174）；②**写线写孔的参数**：`pcb_PrimitiveLine.create(net, layerId, x1,y1,x2,y2, 8, false)` 的 layer **必须是真实层 id 1/2/15/16**（传 0/1/2/3 索引 484/696 抛 `primitiveId undefined`，K70）；`pcb_PrimitiveVia.create(net,x,y,12,24)`；写完核 `okL==LINES.length` 再 save；③**栅格留距按 DRC 实测口径**（Track↔Via 0.59843mm / Track↔Slot 1.1811mm，不是规则表 0.152mm，K71），并把**封装内 FILL(layerId 12) 圆孔**从 `.epcb2` 解析出来做禁布（J1 e55/e56 r=11.811mil、MK1 e18 r=4.921mil，K72）；大电源焊盘被自身 FILL 包住时先放 PRESEED 逃逸线再布；④**BLOCKER：同会话 wipe→emit 后 DRC 是脏读数**（716≠708、报 74 NC 但几何连通）→ **必须关会话重开全新会话复核**（waitForReady 重试→openProject→openDocument(pcb.uuid)→`waitForDocumentReady(tab,30000)`→activateDocument→sleep→getAll；缺 wait 会 pads=null，K73），新会话 `passed/total 0` 才下结论；⑤**双证**：新会话 DRC + 自写并查集几何连通（0 孤岛，TH pad 按 [1,2,15,16] 全层碰触，K74）；写回数与回读数差几段=交叉点自动打断，不是脏数据；⑥**导出三件**用 `skill/scripts/export_fab.js`（遍历选 `components>0` 的 PCB2，K47），核 Gerber 含 InnerLayer1/2 与 Via 钻带、GKO=板框尺寸、BOM/网表非空，导完再拷回仓库并逐文件 md5 核对；⑦可打样六判据全绿才写「布线级可打样」，并如实列残留（规则模板未切 4 层/未覆铜/旧命名附件仍在/功能占位 NC 等），下单付款签字仍须本人。
19. **板框图元坐标语义纠错与可打样修复（见 `references/66.md`）**：①**`["R", x, y, w, h, 0, 0]` 的 (x,y) 是左上角（y=上边、高度向下延伸）**——`["R",0,0,3900,3900]` 实际占 y[-3900,0]（Gerber GKO 同证），要覆盖 x,y∈[0,3900]mil(99.06mm) 必须写 `["R",0,3900,3900,3900,0,0]`（K75）；判「器件在框内」按真实框几何/Gerber GKO 核，不拿 0~3900 数字区间当框；②**焊盘全局坐标只信 `pcb_PrimitivePad.getAll()` 的 x/y**（离线 `.epcb2` PAD 记录相加会误判 J1 全出框，K76）；改框后逐颗复核焊盘 bbox 最小边（本单 J1 x 190→290 +100mil 后 minx 2.55mm）；③**设计规则模板 headless 不可切换**（`overwriteCurrentRuleConfiguration`/`saveRuleConfiguration` 系统名均 false）——`RULE_TEMPLATE` 只是来源标签、实际规则看 `RULE`，须用 `getCurrentRuleConfiguration()` 与 `getRuleConfiguration('JLCPCB Capability(Multiple Layers Board)')` 数值逐项比（K77；本单 Two Layers 等于/严于多层模板：间距同值、线宽下限 0.127≥0.102、过孔 0.30/0.50≥0.20/0.30），数值不劣于所需层数即可用、不虚改标签；④**多个 PRESEED 逃逸 stub 是独立铜岛**：必须先用 A* 把每个 stub 岛连回主岛（同网网格内绕障）再并网，硬写跨网连线要查交叉（GND 横线跨 +5V 竖线报 Safe Spacing，K78）；⑤**内层 GND 覆铜可程序化**：`pcb_PrimitivePour.create(net, layer, polygon, 'solid', false, name, 0, 10, false)` + `rebuildAllCopperRegions()`（返回 poured/fills），save 后重开新会话核 DRC 与 Gerber `Copper Areas`（K79；旧 K15「纯 API 覆铜空」在 4 层工程不成立）；⑥**Gerber 坐标入框校验**先剔除 `%FSLAX45Y45*%`（防 X45Y45 误报 0.00045mm）、`GDD` 含钻孔图例可越界不判，只核 GTL/GBL/G1/G2/GTO/GBS/GTS/GBO/GTP/DRL（K80）；⑦可打样六判据全绿才写「可打样」，残留如实列（规则模板标签未切/功能占位 NC/下单付款签字须本人）。
20. **天线净空区覆铜与芯片模组可安装性（见 `references/67.md`）**：①**内层覆铜也必须避让天线净空区**（本单 x1600~2400/y3290~3900mil）——DRC 只查间距/连通，**DRC=0 不能证明天线区无铜**（K81），逐层 Gerber 对天线 zone 做坐标计数 + G36 实心轮廓逐点命中测试；②`pcb_MathPolygon.createComplexPolygon([R1,R2,R3])` 传给 `pcb_PrimitivePour.create` **只保存首个矩形**（K82），多块挖空须分别 `createPolygon`+`create` 多个 pour，再 `rebuildAllCopperRegions()`；③本单修后六块内层 GND pour（每层下主体+净空区左右带）、新会话 pads174/lines741/vias39/DRC passed/0、Gerber G1/G2 Copper Areas 25/24 且天线区全层无铜；④芯片模组可安装性证据：U1=`ESP32-S3-WROOM-1-N8R8`/`C2913201`/`WIRELM-SMD_ESP32-S3-WROOM-1`(41 脚)、顶层 paste 51 个开口、BOM 含 CH340C/AMS1117-3.3/Type-C/OV2640/OLED/INMP441；⑤打样交的是**裸板**，元件须焊/贴片，U3/U4 充电链路占位 NC、下单付款签字本人。
21. **电池充电链路补建与全板重画（见 `references/68.md`）**：①换不同脚数器件禁 `replace`（引脚号集合不一致被拒 `REPLACE_REJECTED`，K83）——`remove({withWires:true})`+`add` 新件、旧件网标随线删须**全量重绑**、新件换新 primitiveId；②`pcb_PrimitiveComponent.modify` 传原理图 primitiveId 会抛 `reading 'isAsync'`（报错不提 ID 错，K84）——按位号从 `pcb_PrimitiveComponent.getAll()` 取 PCB id；③布线器 `ORDER` 网序是收敛关键——新增大电流网（VBAT）append 到尾部会布不通（起点焊盘被围死 `exp=0`，K85），按扇出难度提前；④内层某块 pour `fills=0` 是几何占满不是失败（K86），验收看 pour 在盘+非净空区有填充+Gerber 天线区 0 坐标；⑤本单方案=TP4056（PROG 2.4k/500mA）+DW01+8205A（串 GND 回路，GND≠BAT_NEG）+双色 LED+ME6211C33 LDO，36 件/207 焊盘/991 线/62 孔/6 块内层 GND；新会话 DRC passed 0+ERC 电气清零（183 全非电气）+44 网 0 孤岛+网表 36 comps/198 脚/147 连/51 NC+三件重导；残留规则模板文字仍未切 4 层、下单付款签字本人。
22. **两层全板重画（用户「布局很乱、USB 插口插不进线、按报名芯片+免费板子尺寸全部重来画」，见 `references/69.md`）**：①**2 层切换判据**——`pcb_Layer.setTheNumberOfCopperLayers(2)` 返 true 后 `getAllLayers()` 仍列 46 个 SIGNAL 层不算数（K87），须 `getTheNumberOfCopperLayers()` **重开会话回读=2** + 导出 Gerber 无 InnerLayer 才作证；②**同网线段自动吸附/拆分**——`pcb_PrimitiveLine.create` 提交 1147 条回读 1123 条（K88），回读数≠提交数不是丢线，连通性以 DRC 为准；③**同会话长时编辑后 checkDetailed 会返脏结果**（本单 104 条假 No Connection，K89）——必须 save→`session close --destroy`→**新开会话重查**才下结论；④**两层高密度布线收敛三要素**（K90）——破坏性 halo 模型下靠 ①PRESEED 逃逸方向（Q1.3 向下）②ORDER 网序（CAM_D6 提到 CAM 网首位）③每改一次核 `unconnected 0` + 并查集逐网复核；⑤**网格并查集只作粗筛**（K91：不同层同格重叠被误当 via 连通、漏判 J1.B1A12 死 stub）——终判靠 LCEDA DRC，报 No Connection 时按 DRC 坐标回读线/孔/焊盘三件定位；⑥**补孔/补线须与同层他网保间距**（K92：GND via@(2076,308) 距 USB_DP 线 4mil 报 Safe Spacing → 落 (2076,302) 各留约 10mil 过）；⑦**底层覆铜同样只落首矩形**（K93=K82 复现）——验收以 epcb2 path / Gerber G36 bbox + 天线净空区计数为准；⑧本单 36 件全重排（J1 贴下沿朝 −y 可插线、U1 天线朝上、J3 左沿竖放）+44 网 1147 段/54 孔+补 1 孔+底层 GND 覆铜→新会话 DRC passed/0、Gerber 15 条目（无 InnerLayer、GKO 99.06mm）、网表 36·198·147·51·44；判「可打样（2 层免费打样口径）」，残留（覆铜只主体带/单面贴装/布线器小段多/下单付款签字本人）如实列。
23. **两层板定稿 v11 布线收口（router15 断点清 DRC 9→0，见 `references/70.md`）**：①**DRC `No Connection` 是 free item 检查**（K94）——只报与同网焊盘「铜上不物理连通」的孤立 Track/CopperRegion/Fill/Line，焊盘/过孔本身永不单独报，「靠覆铜看着挨着」不算连通；按 DRC 给的对象 id 回读线/孔/焊盘定位；②**Slot Region 非工程 Region 对象**（K95）——由 DRC 从 J1/MK1 的 SLOT 孔焊盘自动生成，改不了只能避让（实测槽间距 1.1811mm）；③**rebuild 后覆铜岛形状会变**（K96）——任何「靠覆铜并入主网」的判断必须 `rebuildAllCopperRegions()` 后以**新会话 DRC** 实测，不按重铺前几何推断；④**headless 会话卫生**（K97）——同一时间只留一个 headless 会话（多会话双向同步互抢写盘）、清场/删图元分块、`invoke` 单次 60s 预算、收尾 `close --destroy` 回收；⑤收尾套路：跑现成补丁脚本（删线/孔 → 加线/孔 → rebuild → save）→ 关会话重开新会话 DRC 复核（K89）→ 终验入框/净空/网表/ERC → 三件重导 → 同步仓库逐文件 md5 → 如实判可打样并列残留；⑥本单 2 层 / 63.5×48.26mm（2500×1900mil）框内 / 36 器件 207 焊盘 / 2006 线 89 孔 / 54 网全通 / 2 块 GND 覆铜（y≤1850 避让天线带）/ 新会话 DRC passed 0 / ERC 209 全非电气 / Gerber 15 条目无 InnerLayer。
24. **全板内置 45° 自动布线 + 音频器件补建（v12，见 `references/71.md`）**：①**先查引擎再动手**（K98）——`pcb_Document.startAutoRouting`/`autoRouting` 自带专业自动布线：`cornerStyle:0`(DEGREE_45) / `existingPrimitiveMode` 取 remove 或 keep / `optimization:1`(COMPLETION) / `layers:[1,2]` / `RoutingNets` / `ignoreNets`，别急着自研迷宫布线器（自研 2 层 57 网两次 7/9 未连）；②**作业模型读法**（K99）——`getAutoJobStatus` 与 `getAutoJobLog` 的 jobId 直接传字符串 `autoroute-1`（传对象返回 undefined 会被误判成作业不存在），几何只在 `completed` 时提交（轮询期间回读 0 线属正常）；③**天线净空区靠禁止区域**（K100/K101）——引擎不认净空带，越界网络要 `pcb_PrimitiveRegion.create(12, createComplexPolygon([矩形 820,1900,780,38]), [5,6,7], 名称, 10, false)`（12=MULTI、5 禁布线/6 禁填充/7 禁覆铜）+ 删该网络全部线孔 + keep 模式 `RoutingNets:[网络名]` 局部重布；**规则不要含 2(NO_COMPONENTS)**（模组外形覆盖天线带 → DRC 报 Prohibited Region 对 Device 的 Other Spacing）；④**加件落位**（K102/K103/K104）——先在旧走线密度图上找 640×440mil 无焊盘低占用空区再按 34mil 间隙做碰撞求解（压主总线走廊必卡死）；原理图 `sch_SourcePrimitiveComponent.add` + `sch_SourcePrimitiveAttribute.addNetLabel`(引脚坐标) + `sch_SourcePin.setNoConnect` → `waitForAllDocsConsistent` + `waitForPersistReady` → `pcb_Document.importChanges(undefined,true)` → `pcb_PrimitiveComponent.modify(id,{x,y})` 摆位；`projectId` 用会话实测值；同一工程出现两个 cli 会话先 `session close --destroy` 多余那个；⑤收尾套路：清线/孔/覆铜（线按 500 段分批）→ 引擎 remove 全板 45° → 重建 2 块 GND 覆铜 + rebuild → 逐段采样核净空带 → 关会话重开新会话 DRC → ERC/网表/三件重导 → 同步仓库 md5 → 如实列残留；⑥本单 2 层 / 63.5×48.26mm / 41 器件 234 焊盘 / 662 线 65 孔（顶 477·底 185·总长 83033mil≈2109mm）/ 线宽 5~20mil 按网络类 / 全部 H·V·45°（其他角度 0）/ 2 块 GND 覆铜 y0~1850 / 净空区 0 铜 / 新会话 DRC passed 0 / ERC 234 全非电气（CHECKFLOATPIN 0）/ 网表 41·225·57·0 单脚网。
25. **局部 keep 重布须核对前后线数差（v13，见 `references/72.md`）**：①**`completed` ≠ 布通**（K105）——官方 `startAutoRouting` 局部 `keep` 模式 + `RoutingNets:['SPK_SD']` 作业返回 `completed`，但该网回读 **0 线 0 孔**（删前 10 线 2 孔）；判成功只能靠**回读差分**：目标网线/孔数 + 全网总线段数，不能只看 `ok:true`/`state`；②**`RoutingNets` 不保证只动指定网**——本次作业期间引擎对其它网另有 +6 段增线（VBAT +1 / +3V3 +3 / IO41 +2），须逐网统计前后线数；③**局部重布前先完整备份该网几何**（layer/x0/y0/x1/y1/w 与 x/y/hole/diameter，不只记 primitiveId），0 线时用备份原样 `pcb_PrimitiveLine.create`+`pcb_PrimitiveVia.create` 恢复 → 重建/刷新覆铜 → `save()` → **关会话新开会话复核 DRC passed/0**；④局部 keep 返回 0 线不要反复重试，原布线 DRC 干净就保持原布线；⑤v13 收口口径：48 器件 259 焊盘 / 56 网 0 单脚网 / 823 线 78 孔全 H·V·45°（other 0）/ 总长 91594mil / 2 块 GND 覆铜 / 新会话 DRC passed 0 / ERC 262 全非电气 0 error / 三件 + 网表文件2.tel（Protel2 53104B）重导。
26. **已布板补孔/挪件改造的局部重布口径（v14，见 `references/73.md`）**：①**四角补安装孔不能硬塞**（K106）——已布线整板的角位常被器件/焊盘/走线占满，先做全板安全落点扫描（板边≥1mm/天线净空/焊盘/过孔/走线/器件实体，5mil 网格；v13 仅 H1，1541 可行点多在底边窄带、四角全占），无净空就按「腾角改造」路线并把方案交用户拍板；②**挪件**（`pcb_PrimitiveComponent.modify(id,{x,y,rotation})`）后先 `save()`+`rebuildAllCopperRegions()` 查 DRC，**只有 No Connection、Safe Spacing=0** 才进重布（本单 J4→(1935,185,90°)、H3→(2350,150) 修一次落点即 0 Safe Spacing）；③**重布前删受影响网络全部铜**（不只 DRC 冲突段）——按 DRC 违规对象反查受影响网络（本单 9 网：`+3V3/BAT_NEG/BAT_RAW/CAM_HREF/CAM_SCL/CAM_SDA/GND/OLED_DC/OLED_RST`），删其全部线+过孔（100 线 11 孔，822→722 线 78→67 孔），再 `startAutoRouting({cornerStyle:0, existingPrimitiveMode:'keep', optimization:1, layers:[1,2], RoutingNets:[...受影响网络]})` → 轮询 `getAutoJobStatus('autoroute-1')` 到 `completed`（本单约 50 秒，progress 49→100）；④**多网清单 keep 重布可布通**（对照 K105 单网 0 线）——完成后回读全网线/孔/器件/焊盘/覆铜计数 + `save()` → **关会话重开新会话**复核 DRC `passed/0`，**以新会话计数为准**（本单同会话 842 线 vs 新会话 841 线）；⑤**原理图加安装孔**——`sch_SourcePrimitiveComponent.add({...ID, libraryUuid, name:'M2铜柱', x,y,designator})` ×N → `sch_Document.save()`+`waitForPersistReady` → `pcb_Document.importChanges(undefined,true)`；ERC 必须逐页 `openDocument`+`activateDocument`+`waitForDocumentReady` 再 `sch_Drc.check(true,false,true)`（单开一页另一页报 `doctype(3) not support check sch drc`；CHECKFLOATPIN 1 组 3 脚=H2~H4 悬空属非电气警告）；⑥v14 收口口径：2 层 2500×1900mil / **51 器件 262 焊盘**（48 原件+3 孔）/ H1(370,135) H2(370,1765) H3(2350,150) H4(2360,1790) 均 `C9900004684`/`TH_BD4.0-D2.0`/单脚悬空 / LCD1(1920,1800) J4(1935,185,90°) / **841 线 78 孔** / 2 块 GND 覆铜 / 新会话 DRC passed 0 / ERC Schematic1 0·Schematic2 263 全非电气 0 error / 三件 BOM 9455B·Netlist 119951B·Gerber 177903B + 网表文件3.tel 54757B（Protel2 51 器件 56 网）。
27. **连接器可插拔性评估与腾空间改造（v15，见 `references/74.md`）**：①**DRC=0 ≠ 能插拔**（K107）——连接器（本单两颗 PH2.0-2PWB 卧贴：J4 电池、J5 扬声器）须按封装机械尺寸（本体 8.0×7.59mm、插入方向 5.6mm、配 PHR-2 胶壳深 4.5~6.4mm）+ 开口朝向 + 300mil 插入走廊量周围器件本体/铜柱/螺丝头/焊盘/走线；v14 虽 DRC passed/0，但 J4 距 H3 铜柱焊盘约 70mil（M2 头 ≥3.5mm 挡）、J5 正上方被 R12/R13/VBAT 走线/C10/C11 占；②**方案按实测可行落点写清位号/坐标/角度**，试排与口头描述有偏差须如实记（本单 J4→(2040,210,0°)、J5→(525,840,180°)、R12→(710,1230)、R13 不动 (510,1250)）；③挪件（`pcb_PrimitiveComponent.modify(id,{x,y,rotation})`）后先 save+rebuild 查 DRC，**只有 No Connection、Safe Spacing=0** 才进重布（本单 20 条=SS8+NC12 → 删网后 28 全 NC/0 SS）；④按 DRC 对象反查受影响网**整网删铜**（本单 6 网 BAT_RAW/BAT_NEG/SPK_P/SPK_N/VBAT/BATT_ADC，110 线 15 孔 → 731 线 63 孔 2 覆铜）→ `startAutoRouting({cornerStyle:0, existingPrimitiveMode:'keep', optimization:1, layers:[1,2], RoutingNets:[...6 网]})` → 轮询 `getAutoJobStatus('autoroute-1')` 到 completed（约 75~80 秒）→ 回读逐网计数（六网恢复 120 线 13 孔；其余网 731→733 +2 引擎附带增线）→ save → **关会话重开新会话**复核 DRC passed/0（同会话 853 线 vs 新会话 852 线，以新会话为准）；⑤**挪件不改网表连接**——`网表文件4.tel` 54757B 与 `网表文件3.tel` md5 完全相同（`f6db0959…`），Netlist.net 同 119951B 但 md5 变（`cc67a5d1…`），BOM 9454B；⑥v15 收口：51 器件 262 焊盘 / 852 线 76 孔 / 2 覆铜 / H1~H4 不变 / Gerber 15 条目无 InnerLayer / PTH 2.5mm 4 孔 / 过孔钻 76 孔 / ERC 沿 v14（原理图两页逐字节一致，Schematic1 0、Schematic2 263 全非电气 0 error）；残留 3.tel 与 4.tel 并存、纸面评估未实插、下单付款签字实物核对须本人。
28. **布局评审先行与单次定稿（v16 规矩，见 `references/75.md`）**：①**顺序铁律**——需求与指标 → 选型 → 输入冻结（模块电路表/引脚表/设计 BOM/逐脚连接表）→ **全部器件一次摆到位 → 布局评审门禁 A~H 逐项实测、问题一次改完、布局定稿 → 才允许布线**；**禁止边布线边改布局、禁止想到一点就改一整套/全板重布**（费算力且反复破坏已布铜，K108）；②**布局评审 A~H 一次全检（含用户未列项）**：A 机械（板框闭合/安装孔对称/孔距边≥1mm/M2 铜柱螺丝头 ≥3.5mm 净距）、B 接口可插拔（USB/Type-C/连接器/插座/按键/开关/测试点/排线座：开口可达 + 插拔走廊 ≥300mil 宽×插入深度（含胶壳/线缆/翻盖）内 0 器件/焊盘/走线/铜柱/螺丝头）、C 天线（伸出板边或净空区无铜无器件无走线无覆铜、远离大电流/晶振/USB、禁止区域 [5,6,7]）、D 电源/热（链路顺、大电流回路 ≥20mil、去耦紧贴、散热铺铜、电池防呆）、E 时钟/高速（晶振近主控包地、差分等长短直/ESD 入口/参考地、时钟短少换层）、F 装配/焊接 DFM（焊盘间隙 ≥0.5mm、极限 0.35mm 标注；单面优先；极性标识；丝印不压焊盘/开窗；钢网不压孔）、G 成本/工艺（层数/板厚/铜厚/线宽线距/孔径符合目标厂与免费口径）、H 定稿（评审单逐项「检项+实测+结论/落点」、0 未决才放行布线；跳项写未检+原因+查法）；③**改布局只局部返工**：更新评审单 → 列受影响网络 → 删受影响网旧铜 → `keep` 局部重布 → save → 新会话 DRC，**不重布未受影响网**（对照 K106/K107）；④**DRC=0 不等于布局/装配/DFM 合格**（K110）——无网络安装孔焊环净空（本板 H1 +5V 9.1mil、H2 6.1~13.3mil）、连接器走廊（R13 压 J5 走廊、R12 压边 11mil）、焊盘间隙（C8–U5 13.8mil）、板边（覆铜 0.36mm/走线 0.61mm）、丝印/钢网（吴工案例 49+128 处）DRC 不报，须用 API 读几何+封装尺寸做离线距离/矩形干涉计算并列入评审单。
29. **布线质量规范与量化复核（不绕线/不拧麻花/无直角，见 `references/75.md`）**：①走线仅 H/V/45°（`cornerStyle:0`），0 直角/0 锐角/0 任意角度；②**绕线比**=实测线长÷理论下界（两焊盘=直线距，多焊盘=欧氏 MST）：≤1.3 优、1.3~1.5 注原因、**>1.5 必须重布**；禁 S 形折返/U 形大回头/同层来回叠绕（拧麻花）；本板 v15 反例：SPK_SD 3.73×、UART_TXD 2.16×、VBAT 1.95×、CAM_HREF 1.75×、BAT_RAW 1.69×、CAM_D6 1.63×（K109）；③**线宽按网络类**：电池/电源干线/功放 ≥20mil（建议 20~30mil），普通信号 8~10mil，时钟/差分按厂商/阻抗要求；禁电源默认 8.84~10mil 长线；④过孔最少化、同网并孔、不用盘中孔（用了须说明）、孔到焊盘 ≥0.3mm、换层就近地回流孔；⑤收尾 0 悬空 stub（单端点无焊盘/过孔/交汇）、0 条 <1mil 微段、0 孤岛线；⑥走线距板边 ≥0.5mm（V-cut ≥1mm）、覆铜退边 ≥0.5mm、覆铜避让天线净空与安装孔焊环（焊环外 ≥1mm 推荐）；⑦布线后跑量化统计（线长/绕线比/角度/线宽/过孔/stub/焊盘间隙/板边），超阈值只重布受影响网（keep）→ 新会话 DRC；⑧DRC passed/0 且量化门禁通过才算布线合格，如实列残留。

## 布局评审先行与布线质量规范（画板/改板强制顺序，2026-12-18 用户立规）

> 用户原话要点：「画图时先确定元器件摆放位置是否合理（USB 口、天线、插座等，包括未列项）→ 合理并改好位置之后再布线；布线不要绕线/拧麻花/有直角，符合行业标准；不要想到一点就改一整套画图布线（浪费算力），把所有合理性检查准确、位置定稿后再布线，注意行业先后顺序」。本节为常驻硬规矩，每次画板/改板必守（同门禁 28/29；详细证据与两官方案例对照见 `references/75.md`）。

### 强制顺序（一步不跳）

需求与指标 → 官方册选型 → 输入冻结（模块电路设计表 / MCU 引脚表 / 设计 BOM / 逐物理引脚连接表）→ 布局摆放（全部器件一次摆全）→ **布局评审门禁 A~H（逐项实测 → 问题一次改完 → 评审单 0 未决 → 布局定稿）** → 布线 → **布线质量评审（绕线比/角度/线宽/过孔/stub/焊盘间隙/板边）** → 新会话 DRC/ERC → 导出/同步 → §13 反哺。

### 布局评审清单（A~H，一次全检）

| 组 | 检项 | 通过判据 |
|---|---|---|
| A 机械 | 板框 / 安装孔 / 螺丝头 | 板框闭合；四角安装孔对称、距边 ≥1mm；M2 铜柱/螺丝头（≥3.5mm）周围净距 ≥1mm（推荐 2mm）；不压焊盘/走线/覆铜 |
| B 可插拔 | USB/Type-C/连接器/插座/按键/开关/测试点/排线座 | 开口朝可达方向；插拔走廊 ≥300mil 宽×插入深度（含胶壳/插头/线缆折弯/翻盖开盖）内 0 器件/焊盘/走线/铜柱/螺丝头；按键/测试点手指探针可达；排线有弯折空间 |
| C 天线 | 模组天线端 / 净空区 | 天线端伸出板边或净空区（无铜/无器件/无走线/无覆铜）；远离充电/功放/晶振/USB；禁止区域 [5,6,7]（不加 2） |
| D 电源/热 | 输入→充电→电池→LDO→负载；去耦；散热 | 链路顺、回路短粗 ≥20mil；去耦紧贴电源脚；LDO/充电/功放铺铜+热过孔；电池座极性防呆 |
| E 时钟/高速 | 晶振 / USB D± / MIPI / DVP / SPI 时钟 | 晶振近主控包地少换层；差分等长短直、ESD 入口近、参考地完整；时钟短且少换层（按板启用） |
| F 装配/DFM | 焊盘间隙 / 贴装面 / 极性 / 丝印 / 钢网 | 焊盘间隙 ≥0.5mm（极限 0.35mm 须标注）；单面贴装优先；1 脚/极性清晰；丝印不压焊盘/开窗；钢网开口不压孔 |
| G 成本/工艺 | 层数 / 板厚 / 铜厚 / 线宽线距 / 孔径 / 过孔 | 符合目标板厂能力与免费打样口径（本板 2 层 63.5×48.26mm） |
| H 定稿 | 评审单 | 逐项「检项+实测/证据+结论/落点」填完、0 未决才放行布线；跳项写「未检+原因+查法」 |

### 布线质量规范

- 角度：仅 H/V/45°；0 直角/锐角/任意角度。
- 绕线比：≤1.3 优；1.3~1.5 注原因；>1.5 必重布；禁 S 折返/U 大回头/同层来回叠绕（拧麻花）。
- 线宽：电池/电源干线/功放 ≥20mil；普通信号 8~10mil；时钟/差分按厂商/阻抗；禁电源默认 8.84~10mil 长线。
- 过孔：最少化/同网并孔/无盘中孔（有须说明）/孔到焊盘 ≥0.3mm/换层就近地回流孔。
- 收尾：0 悬空 stub、0 条 <1mil 微段、0 孤岛线；走线距边 ≥0.5mm（V-cut ≥1mm）、覆铜退边 ≥0.5mm、覆铜避天线净空与安装孔焊环。
- 复核：布线后量化统计超阈值清单 → 只重布受影响网（keep）→ save → 新会话 DRC → 如实列残留。

### 单次定稿与返工纪律

1. 开工先列全项清单一次审全，不「想到一点改一整套/全板重布」。
2. 评审问题合并一张修改单 → 一次改完摆位 → 复跑全部检项 → 定稿 → 一次布线。
3. 布局必须改时：更新评审单 → 受影响网清单 → 删受影响网旧铜 → `keep` 局部重布 → save → 新会话 DRC；不重布未受影响网。
4. 输入冻结：模块电路设计表、MCU 引脚表、设计 BOM、逐物理引脚连接表先冻结，原理图网表与冻结表核对通过才进 PCB（FOC 案例口径，见 `references/75.md` §2.3）。

## 八阶段工作流（输入 / AI 做什么 / 人做什么 / 输出 / 证据）

> 顺序执行，每阶段产出留证据；阶段④的生成口径**已按最新实证修正**（见下方 ⚠️），不得照抄 docs/14 第27行旧表述。

### ① 一句话构想
- 输入：目标板一句话（如"ESP32-S3 最小系统，带 PSRAM、2 层板"）。
- AI：收敛为可执行构想句，分清"作品本体=工作流 / 载体=板"。
- 人：拍板方向与范围（先最小系统，不贪大）。
- 输出：一句构想 + 赛道/载体/工具口径。
- 证据：项目 README 参赛信息（`references/14` §2 阶段①）。

### ② 拆指标
- 输入：构想句 + 交付约束（最小系统、ERC=0）。
- AI：拆成可判定指标表（主控带 PSRAM / 3.3V 峰值余量 / EN 复位 / strapping / USB 下载 / 去耦 / 天线净空 / ERC·DRC），每项给"指标→验证方式→出处"。
- 人：审核指标取舍，确认不贪大。
- 输出：需求与指标表。
- 证据：`references/01`；`references/14` §2 阶段②。

### ③ 查官方册选型（不编造是底线）
- 输入：指标表 + 官方 Datasheet / 硬件设计指南。
- AI：联网**只读**查官方册，逐项坐实参数，标"文档名 + 章节/表号"；查不到写"待确认 + 原因 + 查法"，不臆造料号/数值。
- 人：最终拍板料号、LDO-vs-DC-DC 选型、采购前锁原厂册。
- 输出：器件选型 + 物料核对 + 关键参数复核。
- 证据：`references/02`、`references/10`、`references/12`；引脚级矩阵 `references/26`。

### ④ 生成（⚠️ 口径已修正：CLI 逐图元，非 GUI 内置 AI）
- **⚠️ 旧口径已证伪**：早期 `docs/14` 第27行写"电路生成靠 GUI 内置 AI"——本机嘉立创 EDA 4.1.128 菜单实测**无** NL→电路生成入口，此说法作废。**不得照抄**。
- **当前定案**：CLI 无单一"自然语言→电路"API（K1，`doc api --search` 搜 AI/生成/许愿全 `total=0`，见 `references/06` K1）。走**路线 B：CLI 逐图元生成**——`dmt_Project.createProject` + `openProject` + `createBoard` 建工程，Source 系列 `sch_SourcePrimitiveComponent.add` 放件（每批 1~2 颗规避 K2 超时），`importChanges(undefined, true)` 同步 PCB（攻克 K3，参数口径见下方 ⚠️），再 DRC/导出。
- AI：逐图元放件用 Source 系列 API（`sch_SourcePrimitiveComponent.add`，每批 1~2 颗避 K2）；同步 PCB 前**先激活目标 PCB**（`dmt_Pcb.getAllPcbsInfo`→`openDocument`→`waitForDocumentReady`→`activateDocument`），再用 `pcb_Document.importChanges(undefined, true)` 强制导入（攻 K3，**勿写 `importChanges(true)`**——true 会落到 uuid 位、force 默认 false 导致空导入，见 references/48 K11）；放件完成后用 `scripts/run_workflow.sh <.eprj3路径>` 跑"doctor→open --path 开工程→导出三件→回读网表"闭环，配合 `scripts/erc_drc_check.js`/`tests` 做 DRC 与格式校验；每步核 `ok` + `value` + 磁盘产物。
- 人：确认生成方向；首次真板封装/电平/天线仍需人工核对。
- 输出：eprj3 工程（原理图 + PCB）+ 导出三件 BOM/网表/Gerber。
- **⚠️ 生成顺序硬门禁（2026-12-18 用户立规，见上节）**：逐图元放件完成后**先做全部摆位与布局评审 A~H 定稿（评审单 0 未决），再布线**；禁边布线边改布局、禁想到一点改整套全板重布（K108）。
- 证据：CLI 实录 `references/31`、验收结论 `references/32`；API 签名现场 `doc api` 实查。
- ✅**K3 已攻克（TASK-063，references/48）**：2026-12-16 眼镜板真跑确诊根因——旧写法 `importChanges(true)` 把 `true` 传给第一个参数 `uuid`、`force` 落默认 `false`（交互确认模式），无头返回 `true` 仅表示"已发起确认流程"、变更从未应用（新坑 **K11**）。正解三步：① `dmt_Pcb.getAllPcbsInfo()`→`openDocument(pcb.uuid)`→`waitForDocumentReady`→`activateDocument(tabId)` 激活目标 PCB（多板工程必须，新坑 **K12**）；② `pcb_Document.importChanges(undefined, true)`（uuid 省略=同 Board 关联原理图，force=true 跳过确认并等待）；③ 回读 PCB 器件 + 网表 components + 磁盘 `.epcb2`。眼镜板实测 PCB 0→19、网表 0→19、磁盘 316B→742382B、三件重导非空。ERC 须先激活目标原理图页再 `sch_Drc.check`（否则 `doctype(3) not support`，新坑 **K13**）。K3 攻下后 DRC 由"导入错误"转为真实悬空脚 No Connection（眼镜板 17 项），属下一层未连线问题、如实记不放宽。

### ⑤ 核对（ERC/DRC/封装/电平/天线）
- 输入：生成的工程。
- AI：按可判定清单核——ERC 0 fatal/0 error、DRC `state:'passed'` 且 `totalCount:0` 且 `failedItems:0`、网表 `components` 非空、BOM 非仅表头、`format validate` error:0；判读坚持 `ok:true`≠业务成功。悬空脚按「有依据才连」处理：电源/地可坐实则绑定网标并显式布线；信号 GPIO 未在 docs/官方册坐实就登记待拍板，不得为消 DRC 臆造连接。DRC 从 No Connection 到 0 的真实避障、过孔尺寸、覆铜不可用兜底见 `references/49_ERC_DRC悬空脚连线实录.md`（K14~K19）。
- 人：人工核对封装/电平/天线净空，打样前逐项签字；"AI 第一版不可直接打样"。
- 输出：验收结论（不硬编码 PASS，真未清零就如实判 FAIL）。
- **布线质量复核（K109/K110）**：DRC/ERC passed/0 后必须再跑布线量化统计（绕线比 ≤1.3 优 / >1.5 重布、角度、线宽、过孔、stub、焊盘间隙、板边）与机械/DFM 评审（安装孔焊环净距、插拔走廊、焊盘间隙、丝印/钢网），超阈值列清单局部返工；DRC=0 不替代评审。
- 证据：`references/09`、`references/04`、`references/13`；脚本 `scripts/erc_drc_check.js`。

### ⑥ 增量改版
- 输入：核对发现的卡点 / 通用预留需求（空闲 GPIO 排针、电源测试点、安装孔、天线净空）。
- AI：按迭代模板小步改，每批 1~2 颗；K3 先单颗验证 `importChanges` 再批量；记录改了什么、验证了什么。
- 人：确认改版方向，不一次堆叠大改。
- 输出：改版后工程 + 改版实录。
- 证据：改版实录 `references/33`、M2 换料复验 `references/43`；迭代模板 `references/p03`。

### ⑦ 闭环复验
- 输入：改版后工程。
- AI：用同一套验收命令序列复测，确认卡点已消、无新引入；三测试案例真跑判 PASS/FAIL。
- 人：核对复验结果，决定进入打样或再迭代。
- 输出：复验记录。
- 证据：`scripts/test_0*.sh` 真跑（一正一反不造假）；测试说明见本包 `tests/README.md`（脱离仓库亦可核验）。

### ⑧ 制造文件导出
- 输入：复验通过的工程 + 坐实物料。
- AI：`scripts/export_fab.js` 导出 BOM/网表/Gerber，核磁盘非空；整理上电六步表与排查树。
- 人：**本人**付款打样、焊板、上电实测、真人录视频、本人提交赛事——AI 一律不代劳。
- 输出：exports/ 三件 + 上电用例。
- 证据：`references/13`；`references/32`。

## AI 与人的分工（红线，贯穿全程）

| 环节 | AI 做 | 人做（AI 不代劳） |
|---|---|---|
| 构想/指标 | 收敛构想、拆指标 | 拍板方向/范围 |
| 选型 | 只读查官方册、核算、标出处 | 定料号、采购前锁原厂册 |
| 生成 | CLI 逐图元搭工程、查 API、坐实卡点 | 首次真板封装/电平/天线核对 |
| 核对 | ERC/DRC/命令序列/上电判据 | 打样前逐项签字 |
| 改版/复验 | 迭代、三测试案例真跑判定 | 应用改动、决定打样或再迭代 |
| 打样/交付 | 整理制造文件/文档/脚本 | 付款打样、真人录视频、本人报名提交 |

三条踩线（务必避开）：①用假结果代替实际运行；②AI 代做本人专属动作；③囤到截止一次性上传（赛事要求真实连续 commit，但本 Skill 不代为 git 写）。

## 赛事实证与证据链（回应报名审核意见）

> 报名初审意见：「交付偏提示词、工程与文档，独立执行入口和跨板能力不清……申报的测试结果未经独立复现。」以下四条逐条对应整改产物，供评委核验：

| 审核要求 | 落点 | 指针 |
|---|---|---|
| 明确可加载的工作流 / 独立执行入口 | SKILL.md frontmatter（name/description/触发词）+ 安装说明 + docs/40 | `references/40.md` |
| 眼镜板以外工程执行同一改版（跨板能力） | 555 呼吸灯工程复跑同一工作流 | `references/p01.md` + `references/41.md` |
| 记录两板网表差异及失败处置 | 555 vs ESP32-S3 网表差异表 + 逐项失败处置 | `references/41.md` |
| 测试结果经独立复现 | 全新会话重跑，附命令/返回/产物证据链 | `references/42.md` |
| 增量改版实证（M2 换料 DRC 复验） | 换 NPTH 孔前后 DRC 如实判 | `references/43.md` |
| 悬空脚连线到 DRC 清零实证 | 电源/地网标→显式走线/过孔→DRC 0；信号 GPIO 不臆造 | `references/49_ERC_DRC悬空脚连线实录.md` |
| 信号脚依据自主查证与 GPIO 分配决策 | 三层依据法（硬约束/外设需求/参考设计）→ 可执行分配表 + 待确认清单 | `references/50_信号脚依据查证与GPIO分配决策.md` |
| 待确认项自主决断（用户全权授权专业判断） | 7 项待确认逐项决断：OLED 4线排布/CC与V3补料/SW1=BOOT/D1不臆造/ERC实跑 + K24~K26 | `references/51_待确认七项自主决断.md` |
| 犯错复盘防复发 + 最终精炼闸门 | K1~K26+S1 六类错误模式 + 逐坑可勾选检查项 + 遇新坑闭环 + 精炼跑通闸门 | `references/52_错误复盘防复发速查.md` |
| 信号网落地连线实证 | 按 docs/48+49 决策表逐脚绑网标（网表已连脚 28→91）+ 补料落地（19→22 器件）+ ERC 5→3 浮脚、DRC 69 未布线如实判不可打样 + K30~K36 | `references/53_信号网落地连线实录.md` |
| 信号网布线 + DRC 清零实证 | 框外料移入框内（22/22）+ 按层判断手工逐网布线（69→25、106 线、无 Safe Spacing）+ ERC 0fatal/117warn + 三件重导 + 残留如实判不可打样 + K37~K41 | `references/54_信号网布线DRC清零实录.md` |
| 旧工程元件入框实证 | 文件级+API 级双重实证两旧工程**无整板板框**（POUR=0、`["R"]`矩形=0，layer48 小矩形=封装 courtyard）+ 入框前提不成立如实判 + 不改实证工程原始状态 + K42/K43 | `references/55_旧工程元件入板框实录.md` |
| 电源地重布与落盘实证 | 跨会话重开核真实基线（推翻上单"106线/DRC25"假象、实为 80线/DRC72）+ save 落盘实证（833295→833926B）+ 并行总线扇出交叉诊断（批量17条 DRC→176 回退、逐条仅2条安全）+ DRC 69 如实判 + K44~K46 | `references/56_电源地重布与落盘实证.md` |
| 电源地封锁诊断与 DRC 清零不可达 | DRC 违规坐标反证 +3V3 y-1750/+5V y-1100 横线封锁（任务书方向正确）+ 密集并口 pad 改线宽 4~8mil 均+4铜厚（与线宽无关、路径撞pad）+ 2层板CLI不可达如实判 + 自动落盘坑 | `references/58_电源地封锁诊断与DRC清零不可达实录.md` |
| ERC 悬空脚坐实（72 脚三分类 + NC 落盘双链路） | 「CHECKFLOATPIN 3」实为 3 组 72 脚（口径推翻）+ 按 docs/48+49 分 A 有意悬空/B 应接线/C 待确认三类 + A 类 28 脚 setNoConnect 坐实 ERC 72→43 + 落盘/画布双链路实证（K50）+ 重开会话复核持久 + 剩余 43 脚如实列不臆造 | `references/59_ERC悬空脚坐实实录.md` |
| 可打样终验（六判据逐项核 + 如实判定） | DRC failed/69 + ERC fatal0/error0 但 CHECKFLOATPIN 2 组=43 脚 + 网表 comp22↔PCB22 同步 + 22/22 器件在框 + 三件齐，逐项 CLI/磁盘证据判定表 + 如实判「可人工核对·不可打样」不放宽 + K51 违规组数≠脚数（展开 primitives 数脚） | `references/60_可打样终验实录.md` |
| 原理图 ERC 悬空清零（接线/标 NC 两层分治） | ERC CHECKFLOATPIN 43→0（6 真接线 U2 D±↔Type-C A6/B6·A7/B7 + 37 标 NC U3/U4/J3/C1C2/机械脚 + 4 注释、不臆造充电回路）+ 双链路落盘 1036587→1057440B + 重开会话复核悬空消失 + 网表 connected 91→97 USB D± 成对 + importChanges 同步 PCB DRC 69→75 显性化如实记 + K55~K57 | `references/62_原理图ERC悬空清零实录.md` |
| 最小系统板补全与 60×45mm 板框（定点补全不重画） | 18→26 件（+R1~R5/C5/C6/SW1/SW2、删 D1 空占位）+ 67 网标 + 46 NC + ERC 电气清零（102 全 OBJECTOUTSIDESHEET）+ 网表 26 件/18 网/无单脚网 + 板框 60×45mm（≤10×10cm，layer11 `["R",0,0,2362,1772,0,0]`）+ 26 颗布局（焊盘 bbox 入框校验）+ DRC 84 全 No Connection 如实判不可打样 + K58~K69 | `references/63_最小系统板补全与板框实录.md` |
| AIGlasses_v2 四层板栅格布线与打样图导出 | 4 层（1/2/15/16 均走线）32 网 0 漏、708 段 + 39 孔（8mil 线/12-24 孔）、总长 53192mil；新会话 DRC `passed/0` + 并查集 0 孤岛；ERC 电气清零（126 全非电气）；原理图 23=网表 23=PCB 23 同步；BOM/网表/Gerber(含 Inner1/2、Via 钻带、GKO 99.06mm) 三件重导 + K70~K74 | `references/65_四层板栅格布线与打样图实录.md` |
| 天线净空区覆铜纠错 + 芯片模组可安装性 | 发现内层GND覆铜铺满天线净空区（DRC 0 但天线失谐）→ 改六块避开净空区的内层pour（K81/K82）+ 新会话 DRC passed/0 + Gerber天线区全层无铜 + U1=ESP32-S3-WROOM-1-N8R8(41脚/钢网51开口) 坐实可焊 + 三件重导(Gerber 122288B/Copper Areas 25+24) | `references/67_天线净空区覆铜纠错实录.md` |
| 制造文件包完整性 + 物料核对 | BOM/网表/Gerber 双命名非空 + Gerber 15 层含 PTH/NPTH/过孔钻孔 + BOM↔网表↔PCB 位号料号三方一致（22/22 零差异）+ docs/10+12 物料逐项出处 + 无独立坐标文件/天线 mm/θJA/选型如实标待确认，AI 只备料不代下单 | `references/61_制造文件包与物料核对实录.md` |
| 板框图元坐标语义纠错与可打样修复（用户「图不在板框里、变成可打样」） | 原板框 `["R",0,0,3900,3900]` 实占 y[-3900,0] → 改 `["R",0,3900,3900,3900,0,0]` 得 GKO 0~99.06mm；J1 移 +100mil（焊盘 minx 2.55mm）；重布 32 网 741 线/39 孔 + 2 内层 GND 覆铜（fills 24/22）；新会话 DRC `passed/0` + 并查集 0 孤岛 + ERC 电气清零（126 全非电气）；BOM 8268B/网表 64209B/Gerber 121729B 全层坐标入框、删旧命名 3 附件；K75~K80 | `references/66_板框图元坐标语义纠错与可打样修复实录.md` |
| 电池充电链路补建与全板重画（TASK-078） | TP4056（PROG 2.4k/500mA）+DW01+8205A 保护+双色 LED+ME6211C33 LDO 替换 AMS1117；14 新件/删旧 U5→36 件 207 焊盘；4 层栅格 A* 44 网 982 段/62 孔（总长 64748mil）+ 6 块内层 GND 避让天线净空；新会话 DRC passed/0 + 并查集 0 孤岛 + ERC 电气清零（183 全非电气）+ 三件重导（BOM 8998B/网表 36 comps·198 脚·147 连·51 NC·44 网/Gerber 138144B 17 条目）；K83~K86 | `references/68_电池充电链路补建与全板重画实录.md` |
| 两层全板重画（TASK-079，用户「布局很乱、USB 插口插不进线、按报名芯片+免费板子尺寸全部重来画」） | 切 2 层（回读=2）+清场重排 36 件（J1 贴下沿朝 −y 可插线、U1 天线朝上、J3 左沿竖放）+44 网 1147 段/54 孔（顶层 759/底层 388）+补 1 孔+底层 GND 覆铜（`GND_BOTTOM` L2 主体带）→新会话 DRC `passed/0`；Gerber 15 条目仅 2 层铜 GTL/GBL 无 InnerLayer、GKO 99.06mm、天线净空区逐层 0 坐标；网表 36·198·147·51·44；K87~K93 | `references/69_两层全板重画实录.md` |
| 两层板定稿 v11 布线收口（TASK-080，16:22 断点收口） | 2 层 / 板框 2500×1900mil（63.5×48.26mm）/ 36 器件 207 焊盘 / 54 网全通 2006 线 89 孔（顶层 1153 段·底层 853 段·总长 86293mil）/ 2 块 GND 覆铜（y 0~1850 避让天线带）/ 跑 patch_gnd6 清 9 条 DRC（6 线+1 孔删、6 线+3 孔加）→新会话 DRC `passed/0` / ERC 209 全非电气 / 天线净空区 0 铜 / 三件重导 BOM 8998B·网表 36·198·54·91519B·Gerber 152478B 15 条目 / K94~K97 | `references/70_两层板定稿v11布线收口实录.md` |
| v12 全板内置 45° 自动布线 + 音频器件补建（TASK-081） | 2 层 / 2500×1900mil（63.5×48.26mm）/ 41 器件 234 焊盘（+U6 MAX98357A、J5 PH2.0-2P、R9 680k、C10 10uF、C11 100nF；麦克风沿用 MK1 INMP441 1 个）/ 57 网（+SPK_P/SPK_N/SPK_SD）0 单脚网 / 662 线 65 孔（顶 477·底 185·83033mil）/ 线宽 5·8.8·10·14.1·17.3·18.8·19.8·20mil / 角度全 H202·V165·45°295（其他 0）/ 内置 startAutoRouting remove+45° 12 分钟 100% 布通 + 禁止区域[5,6,7] 护天线净空 + keep 重布 CAM_SDA/OLED_RST / 新会话 DRC passed 0 / ERC 234 全非电气 / 三件重导 BOM 9245B·网表 102820B·Gerber 150487B 15 条目 / K98~K104 | `references/71_v12全板内置45度自动布线实录.md` |
| v13 小改 + 官方 45° 全板重布 + 局部 keep 重布 0 线（TASK-082） | 2 层 / 2500×1900mil / **48 器件 259 焊盘**（U5→ME6217C33M5G 800mA、R12/R13 100k 分压 BATT_ADC+C12、CHRG/STDBY→J3.5/J3.6·GPIO19/20+R10/R11 10k 上拉、SW3 SS-12F44 串 BAT_RAW→VBAT、MK2 INMP441 并 I2S 总线 L/R=+3V3）/ **56 网 0 单脚网** / **823 线 78 孔**（H256·V208·45°359·other 0，总长 91594mil）/ 2 块 GND 覆铜 / 新会话 DRC passed 0 / ERC 262 warn 全非电气 0 error / 清场+startAutoRouting remove 45° 约 22 分钟 completed / 局部 keep 重布 SPK_SD 返回 completed 但 0 线 → 恢复原 10 线 2 孔、引擎另增 6 线（VBAT+1/+3V3+3/IO41+2）→ rebuild 后 DRC passed 0 / 三件重导 BOM 9447B·Netlist 116228B·Gerber 176078B + 网表文件2.tel 53104B / **K105** | `references/72_v13小改全板45度重布与局部keep重布0线实录.md` |

| v14 四角补装 M2 安装孔 + 腾角改造 + 局部 9 网 keep 重布（TASK-084） | 2 层 / 2500×1900mil / **51 器件 262 焊盘**（+H2/H3/H4 `C9900004684`/`TH_BD4.0-D2.0` 单脚悬空；H1(370,135) H2(370,1765) H3(2350,150) H4(2360,1790)）/ 腾角：LCD1 (2080,1800)→(1920,1800)、J4 (2280,240)→(1935,185,90°) / 挪件后 DRC failed 56（SS41+NC15）→ 删受影响 9 网全部铜（100 线 11 孔，822→722 线 78→67 孔，DRC29→修落点剩 28 NC/0 SS）→ `startAutoRouting` keep + RoutingNets 9 网（autoroute-1，约 50 秒 completed）→ 同会话 842 线 vs **新会话 841 线 78 孔 2 覆铜 DRC passed 0** / ERC Schematic1 0、Schematic2 263 全非电气 0 error（CHECKFLOATPIN 1 组 3 脚=H2~H4 悬空）/ Gerber PTH 2.5mm 钻 4 个 / 三件重导 BOM 9455B·Netlist 119951B·Gerber 177903B 15 条目 + 网表文件3.tel 54757B（Protel2 51 器件 56 网）/ **K106** | `references/73_四角补装M2安装孔腾角改造与局部9网keep重布实录.md` |

| v15 两颗 PH2.0 插座插拔空间评估 + 腾空间挪件 + 局部 6 网 keep 重布（TASK-085） | 2 层 / 2500×1900mil / **51 器件 262 焊盘**（挪件不增减件）/ 用户「两个插座周围有东西，到时候好插吗」→ DRC=0 但 J4 (1935,185,90°) 距 H3 约 70mil、J5 (620,840,0°) 正上方被 R12/R13/走线占 → 用户拍板「两个都调（推荐）」：J4→**(2040,210,0°)** 开口朝底边、J5→**(525,840,180°)** 开口朝上、R12→**(710,1230)**（R13 不动）→ 挪件 DRC **20**（SS8+NC12）→ 删受影响 6 网全部铜（BAT_RAW/BAT_NEG/SPK_P/SPK_N/VBAT/BATT_ADC，110 线 15 孔，841→**731 线 63 孔**，DRC 28 全 NC/0 SS）→ `startAutoRouting` keep + RoutingNets 6 网（autoroute-1 completed，约 75~80 秒）→ 同会话 853 线 vs **新会话 852 线 76 孔 2 覆铜 51 器件 262 焊盘 DRC passed/0** / 六网恢复 120 线 13 孔 / H1~H4 不变 / ERC 沿 v14（原理图字节一致，Schematic1 0、Schematic2 263 全非电气 0 error）/ Gerber 15 条目无 InnerLayer、PTH 2.5mm 4 孔、过孔钻 76 孔 / 三件重导 BOM 9454B·Netlist 119951B·Gerber 174854B + 网表文件4.tel 54757B（与 3.tel md5 相同，挪件不改连接）/ **K107** DRC=0≠能插拔、挪件后先查 DRC 再整网删铜重布、以新会话为准 | `references/74_两个PH2.0插座插拔空间评估与腾空间局部6网keep重布实录.md` |

| v15 只读布局/布线质量审查 + 布局评审先行立规 + 两官方案例对照（TASK-086，不改板） | 只读审查 v15（51 器件/262 焊盘/852 线/76 孔/2 覆铜/DRC passed 0）：绕线比 SPK_SD 3.73×、UART_TXD 2.16×、VBAT 1.95×、CAM_HREF 1.75×、BAT_RAW 1.69×、CAM_D6 1.63×；J5 走廊内 R13(510,1250)/R12 压 11mil；H1 +5V 9.1mil、H2 CAM_SCL·GND 6.1mil/CAM_HREF 6.8~9.0mil/+3V3 12.4mil；电源 8.84~10mil；4 处悬空 stub+11 段 <1mil；C8–U5 13.8mil；铺铜退边 0.36mm/走线 0.61mm；0 非 45°/90° 线、0 盘中孔、天线区干净 → 立 skill 常驻「布局评审先行」节 + 门禁 28/29 + K108~K110；对照吴工副屏（先接口再主控、DRC 后查丝印 49+128 处/钢网 4 处、Gerber 独立连通）与 FOC 驱动板（冻结四表、网表核对后才 PCB）；本轮不改板 | `references/75_布局评审先行与布线质量复核实录.md` |

> 本包随 GitHub 仓库分发、保持连续 commit；评委 clone 后可复现全部证据链。证据链正文已内嵌于 `references/`（脱离仓库亦可逐条核验），仓库内可按文首锚点路径与源 commit 核对 git 历史原文。

## 参考文件（内嵌正文副本 + 权威源锚点，供评委核验）

> 本文件为**赛事提交版**：`references/*.md` 是**内嵌正文副本**——每份开头有权威源锚点（源路径 + 源 commit `c7c9f1a`），随后逐字复制仓库 `docs/`、`prompts/` 对应正文；脱离本仓库单独分发亦可读可用、不失效，仓库内可按锚点 git show 核验一致。来源清单见 `references/00_来源与版本清单.md`。

- 提示词四份：`references/p00.md`（官方配置）、`p01.md`（555 练习·跨板证据）、`p02.md`（ESP32 最小系统）、`p03.md`（迭代改版模板）
- 引脚电平封装矩阵：`references/26.md`；验收清单：`references/09.md`；CLI 能力边界与卡点 K1~K5：`references/06.md`
- 方法论主文档：`references/14.md`（**注意其第27行旧表述已作废，以本 Skill 阶段④为准**）
- 需求/选型/核对/物料/参数/上电：`references/01.md`、`02.md`、`04.md`、`10.md`、`12.md`、`13.md`
- CLI 生成/验收/改版实录：`references/31.md`、`32.md`、`33.md`
- 赛事实证链：`references/40.md`（可加载包说明）、`41.md`（跨板+网表差异）、`42.md`（独立复现）、`43.md`（M2 换料复验）
- 运行/核验辅助：`tests/README.md`（三测试案例运行口径，脱离仓库亦可核验）、`references/46_覆盖度矩阵与AB对照设计.md`（H1 覆盖矩阵 + H3 A/B 对照设计，A/B 结果如实标注待实跑）
- 真跑反哺：`references/47_AI眼镜板真跑实录与K7-K10.md`（用本 Skill 真画 AI 眼镜成品板全程实录：19 器件/11 网标/三件导出，ERC 36warn、K3 复现、新卡点 K7~K10 与库符号差异 S1；如实判未达可打样）
- K3 攻克反哺：`references/48_K3攻克与网表坐实实录.md`（TASK-063 真跑攻下 K3：根因 `importChanges(true)` 参数错位、正解 `importChanges(undefined,true)`+激活目标 PCB，PCB 0→19/网表 0→19/磁盘 742KB；新坑 K11 参数错位、K12 多 PCB 未激活、K13 ERC 查错页；ERC 36warn/DRC 17 No Connection 如实判未达可打样）
- DRC 清零反哺：`references/49_ERC_DRC悬空脚连线实录.md`（TASK-064 真跑：导入后 DRC 18→36 是未布线显性化、19 个电源/地网标坐实、显式走线/过孔把 DRC 36→0、三件重导非空；新坑 K14~K19：DRC 上升判读、API 覆铜重建空、批量删线失败、过孔尺寸硬指标、安全间距绕障、原生分割 ID 失效；ERC 5 组信号浮脚未坐实，不虚勾最终可打样）
- 信号脚依据反哺：`references/50_信号脚依据查证与GPIO分配决策.md`（用户「不懂提供依据」→ 三层依据法自主查证：①原厂册硬约束（R8 的 Octal PSRAM 占 GPIO33~37、strapping、flash 占用）②19 器件信号需求（以工程符号脚位为准）③官方开发板成熟 pin map；产出可执行的 GPIO 分配决策表 + 7 项待确认；新坑 K20~K23：R8 占 33~37、OV2640 符号脚序与通用模块不同禁照抄、Type-C CC 下拉/CH340C V3 退耦易漏料、ERC 报 5 组浮脚≠只 5 组悬空；决策≠已连线≠可打样）
- 待确认决断反哺：`references/51_待确认七项自主决断.md`（用户「专业判断全权授权」→ docs/48 的 7 项待确认 AI 自主决断 0 项退回：OLED 6PIN 按主流 4 线 SCL/SDA/RST/D/C（修正两线低估）、Type-C CC 补 2×5.1k、CH340C V3 补 100nF、SW1=BOOT 键、D1=1N4148WS 信号二极管不臆造留空+注释、ERC 以实跑为准；新坑 K24~K26：6针 OLED 是 4 线非 2 线、供电模式决定 V3 退耦接法且易漏料、无标注信号二极管禁臆造用途）
- 防复发速查反哺：`references/52_错误复盘防复发速查.md`（用户「犯错必复盘防复发」→ 台账 `中控/错误复盘与防复发台账.md` 的 skill 内嵌速查版：K1~K26+S1 六类错误模式 + 逐坑可勾选防复发动作 + 遇新坑6步闭环 + 最终提交前精炼版重写/跑通闸门；skill 升 v1.7.0）
- 信号网落地反哺：`references/53_信号网落地连线实录.md`（TASK-065 真跑：按 docs/48+49 决策表逐脚绑 54 网标（U1 按 pinName 动态取坐标）、补料 R1/R2/C4 落地（19→22 器件）、D1 留空+注释、`pcb_Document.importChanges(undefined,true)` 同步、ERC CHECKFLOATPIN 5→3（117 warn/0 fatal）、DRC 69 项 No Connection 未清零如实判不可打样、三件重导非空；新坑 K30~K36：pinNumber≠GPIO 名、补料位号冲突、库属性禁覆盖、同步 API 对象错、切页后 PCB getAll 空、autoRouting 0/N、shell 生成 JS 引号被吃；skill 升 v1.8.0）
- 信号网布线反哺：`references/54_信号网布线DRC清零实录.md`（TASK-066 真跑：框外补料 C4/R1/R2 网格搜索安全落点移入板框（22/22 入框、超长跨距 6120mil→70mil）、autoRouting 累计 3 次 0/N 转手工、**按层判断净空翻案**（顶层只查 layer1 线、TH pad 顶底可见，19/24 网可顶层直连、2054mil 长距直线安全，推翻 K35 旧结论）、逐网布线 DRC 69→25（清 44 项、106 线、无 Safe Spacing）、ERC 0fatal/117warn、针对 PCB2 重导三件（网表 61958B/comp=22、Gerber 78978B）、残留 24 项被电源地网格封锁如实判不可打样；新坑 K37~K41：beginCommandGroup 需 groupId、getAll(layer) 传参返 0、净空按层判断、export_fab 写死 PCB1 空板、补料须在框内；skill 升 v1.9.0）
- 旧工程入框反哺：`references/55_旧工程元件入板框实录.md`（TASK-067 真跑：esp32 最小系统 18 件/555 练习板 2 件基线导出，**推翻任务书前提**——两旧工程无整板板框图元（文件级 POUR/R矩形=0、API 级 Pour/Region/Polyline/Line 全 0，layer48 小矩形=封装 courtyard；反证 555 U1 焊盘 y 跨 217.9mil>"框"内高 153.5mil），如实判「入框前提不成立」、不臆造板框/不改实证工程原始状态；新坑 K42=入框前先核板框存在性+别把 courtyard 当板框、K43=单文件 eprj3 首次 getAllPcbsInfo 返空需 getCurrentProjectInfo 预热；skill 升 v2.0.0）
- 电源地重布反哺：`references/56_电源地重布与落盘实证.md`（TASK-068 真跑：重开 2 个独立会话+文件级核对，**推翻上单"106线/DRC25"瞬时假象**、磁盘真实 80线/DRC72（上单布线未 save、destroy 后丢失）；布 CC1/CC2/U2_V3+显式 save 磁盘 833295→833926B 坐实落盘；批量 17 条并行总线顶层直线在 U1 扇出区交叉 DRC→176（Track↔Track 铜厚 142）→按 id 精确回退；逐条布+即时 DRC 仅 CAM_D9/CAM_RESET 2 条安全、DRC 72→69；最终 85 线/DRC69/三件针对 PCB2 重导 comp=22、如实判不可打样；新坑 K44=布线后必须 save 否则 destroy 丢失、K45=密集并行总线禁一次性顶层直线（扇出区交叉、须逐条+增量≥2 回退）、K46=跨会话续作前重开会话核真实基线不盲信上单报告；skill 升 v2.1.0）
- K29 专项攻反哺：`references/57_K29专项攻会话上下文与测试脚本假FAIL.md`（TASK-073 四组独立真跑：**K29 原症状已消**——实证 `waitForReady=[false,false,true]` / pcbs+sches 非空 / projectReady:true，系 K27+K28 修复所致；真正卡点是两个脚本缺陷：① test_03 `export_fab.js` 写死 `pcbs[0]`=空板→"PCB PCB1 未就绪"假 FAIL（**K47**：导出前遍历选 `components>0` 的 PCB，不写死首板）；② test_02 `erc_drc_check.js` 逐页/逐板 `waitForDocumentReady(60000)` 累积超时→120s REQUEST_TIMEOUT，而单次 `sch_Drc.check` verbose 仅 21ms（**K48**：等待超时 60000→15000、未就绪快速跳过、判定逻辑不改）；两处副本 tests/+skill/scripts 同步。修后 test_03 PASS(13.3s)、test_02 目录工程 PASS(14.4s)、不再超时；单文件 eprj3 工程仍命中 K43 如实记 FAIL 不硬套；skill 升 v2.2.0）
- 电源地封锁诊断反哺：`references/58_电源地封锁诊断与DRC清零不可达实录.md`（TASK-069 真跑：DRC 违规坐标精确落在 +3V3 y-1750 / +5V y-1100 顶层横线，坐实任务书「电源地让路」方向正确；但密集并口 pad 50mil 间距下，折线扇出首段 +5 铜厚、改线宽 4~8mil 恒 +4（路径撞 pad、与线宽无关），确认双重瓶颈=顶层横锁+U1 扇出 pad 密集；2 层板 CLI 逐图元下 DRC=0 不可达，须重排布局/4层板/埋盲孔（高风险另决策），如实判 DRC69 不可打样；新坑 K49=headless create/delete 经双向同步自动落盘、测试增删须 delete+save+重开会话复核线数（本单 CAM_D2 残留 86线→清理回 85/69）；因 TASK-073 并发占用 docs/54+refs57+K47/K48+v2.2.0，本单顺延为 docs/55+refs58+K49+v2.3.0 无覆盖；skill 升 v2.3.0）
- ERC 悬空脚坐实反哺：`references/59_ERC悬空脚坐实实录.md`（TASK-070 真跑：**推翻任务书「CHECKFLOATPIN 3=3 脚」口径**——实测 3 组共 72 脚（30/30/12）；按 docs/48+49 硬约束逐脚三分类——A 明确有意悬空（符号 NC/未用 MODEM/SBU/有意留空）标 NC、B 应接线（U2.5/6 D+/D-→USB 等有依据但需布线、不因 DRC 瓶颈在原理图层臆造 NC）、C 待确认（U3/U4/J3 脚查不到标「待确认+查法」）；strapping/USB/UART0/Octal-PSRAM 脚绝不乱标 NC；先行单测 U2.7 证 NC 有效（72→71）但**必须等画布一致+落盘就绪**；A 类 28 脚批量 setNoConnect 全部 applied、ERC 71→43、磁盘 1025470→1036587B、重开会话复核 ERC 43 持久；**新坑 K50=setNoConnect 落盘与画布两条独立链路（waitForAllDocsConsistent 只更新画布、waitForPersistReady 才写盘、ok:true≠落盘），必须 setNoConnect+双 wait+重开会话复核四步**，根治 TASK-051「标了 NC 但 ERC 仍报」；剩余 43 脚 B/C 类如实列、ERC 未清零判不可打样不虚勾；skill 升 v2.4.0）
- 原理图 ERC 悬空清零反哺：`references/62_原理图ERC悬空清零实录.md`（TASK-074 真跑：承接 TASK-070 剩余 43 脚，按用户拍板「ERC 清零·诚实标注」四分类——6 脚真接线（U2.5/6 D±↔Type-C A6/B6/A7/B7 正反插两对，绑 USB_DP/USB_DN）、37 脚标 NC（U3 TP4056/U4 DW01 第4周扩展占位外围件未设计、J3 排针、J1 机械脚 1/2/3/4、C1.2/C2.2 电源域未定）、4 条注释、不臆造充电回路；双链路落盘 1036587→1057440B + 重开会话复核 ERC CHECKFLOATPIN 消失（剩 120 warn 全图框外对象非电气）；网表 connected 91→97 USB D± 成对坐实无孤立网；`importChanges(undefined,true)` 同步 PCB、DRC 69→75 显性化如实记；**新坑 K55=原理图绑网标与 PCB 布线两层分治不能因 DRC 瓶颈拖延/掩盖、K56=Type-C A6/B6·A7/B7 正反插两对都要接同一网（pin1/2/3/4 是机械脚）、K57=原理图改动必须 importChanges 同步 PCB 否则网表脱节且新增 No Connection 如实记**；skill 升 v2.6.0）
- 最小系统补全与板框反哺：`references/63_最小系统板补全与板框实录.md`（ESP32-S3 最小系统板副本定点补全：18→26 件（新增 R1~R5/C5/C6/SW1/SW2、删 D1 全 NC 占位）、67 网标+46 NC 一次 applied、网表 26 件/18 网/无单脚网、ERC 102 条全 OBJECTOUTSIDESHEET 电气清零、PCB 同步 26 颗、板框 60×45mm（2362×1772mil，≤10×10cm 免费口径）、26 颗布局经焊盘 bbox 入框校验、重开会话复核持久；DRC 84 条全 No Connection 未布线如实判「可人工核对·不可打样」；**新坑 K64 批处理先判 JSON 结构、K65 getAll().pads 无几何须读磁盘 PAD 记录、K66 布局禁按中心点判入框、K67 四脚轻触开关常通组分接、K68 OBJECTOUTSIDESHEET 非电气错、K69 交叉连接按同网判**；并补录挂账 K58 headless autoRouting 假 success、K59 DRC 按 errorType 分流、K60 密脚 dog-bone 密度极限、K61 反斜杠路径写盘失败、K62 空网 DRC 假通过、K63 createBoard 重名/孤儿板；另补 K52~K54（相对路径 open pending / getStackup 与磁盘矛盾 / getGerberFile 存盘 API）；skill 升 v2.7.0）
- 打样布线反哺：`references/65_四层板栅格布线与打样图实录.md`（用户「画后期用于打样的图」→ 副本上 4 层栅格 A* 32 网全通 708 段/39 孔、重开新会话 DRC `passed/0`、BOM/网表(23 comp/165 脚/103 连/32 网)/Gerber(17 条目含 InnerLayer1/2+Via 钻带) 三件重导并 md5 对拷；**新坑 K70 layer 参须真实层 id、K71 留距按实测 clearance 0.59843mm 非规则表、K72 封装 FILL(layer12) 是 Slot 禁布须解析 .epcb2、K73 同会话 wipe→emit DRC 脏须重开新会话（并 waitForDocumentReady）、K74 自写并查集与 DRC 双证+自测脚本**；残留如实列：规则模板未切 4 层/未覆铜/旧命名附件仍在/功能占位 NC；skill 升 v2.8.0）
- 可打样修复反哺：`references/66_板框图元坐标语义纠错与可打样修复实录.md`（用户「图不在板框里、变成可打样」→ 根因=`["R",x,y,w,h]` 的 y 是上边沿、原 `["R",0,0,3900,3900]` 占 y[-3900,0]；改 `["R",0,3900,3900,3900,0,0]` 后 GKO=0~99.06mm；焊盘坐标只信 `pcb_PrimitivePad.getAll()`（离线拼接误判 J1 全出框）；J1 移 +100mil；重布 32 网 741 线/39 孔（含 4 条 PRESEED stub 岛 A* 并回主岛）；2 内层 GND `PrimitivePour.create`+`rebuildAllCopperRegions`（fills 24/22）；新会话 DRC passed/0+并查集 0 孤岛+ERC 126 全非电气；三件重导 BOM 8268B/网表 64209B/Gerber 121729B（17 条目）全层坐标入框、删旧命名 3 附件；**新坑 K75~K80：R 矩形 y 语义、焊盘坐标别离线拼、规则模板 headless 不可切（数值比对不虚改标签）、PRESEED stub 独立岛须 A* 并网、内层覆铜可用、Gerber 校验剔格式串/不判 GDD**；skill 升 v2.9.0）
- 天线净空覆铜反哺：`references/67_天线净空区覆铜纠错实录.md`（用户「能安装芯片模组了吗」→ 发现内层GND覆铜盖住天线净空区、DRC=0 也不证明天线区无铜；改六块避让净空区的内层pour、新会话DRC passed/0、Gerber逐层天线区无铜；U1=ESP32-S3-WROOM-1-N8R8/C2913201(41脚)与钢网51开口坐实可安装；新坑 K81/K82；skill 升 v2.9.1）
- 电池充电链路补建与全板重画反哺：`references/68_电池充电链路补建与全板重画实录.md`（TASK-078 用户「换一个模型重新画、自己发挥」→ 自定方案 TP4056 PROG 2.4k≈500mA + DW01+8205A（串 GND 回路、GND≠BAT_NEG）+ 红/绿双色 LED + ME6211C33M5G-N LDO 替换 AMS1117；14 新件/删旧 U5/48 网标 4 NC→37 器件 ERC 183 全非电气 CHECKFLOATPIN 0；PCB 36 件 207 焊盘；4 层栅格 A* 44 网 982 段/62 孔/总长 64748mil（L1 637/L15 146/L16 121/L2 87）+ 6 块内层 GND 覆铜避让天线净空；新会话 DRC `passed/0` + 并查集 0 孤岛 + 三件重导 BOM 8998B/网表 90336B(36 comps·198 脚·147 连·51 NC·44 网)/Gerber 138144B 17 条目天线区逐层 0 坐标；**新坑 K83=replace 脚数不一被拒须 remove+add 且旧网标全量重绑、K84=modify 传 SCH primitiveId 抛 `reading 'isAsync'` 须用 PCB id、K85=布线器 ORDER 网序（VBAT 不提前 uncon=1）、K86=内层左带 fills 0 是几何占满非失败**；skill 升 v2.9.2）
- 两层全板重画反哺：`references/69_两层全板重画实录.md`（TASK-079 用户「布局很乱、USB 插口插不进线、按报名芯片+免费板子尺寸全部重来画」→ 2 层免费口径（≤100×100mm/1.6mm/1oz）+ 全功能 36 件：切 2 层回读=2 + 清场重排（J1 贴下沿朝 −y、U1 天线朝上、J2 左移、J3 左沿 90°竖放、电源区右下）+ 栅格 A* 44 网 1147 段/54 孔（顶层 759/底层 388、总长 71230mil）+ 补 1 颗 GND 孔 + 底层 GND 覆铜（`GND_BOTTOM` L2 主体带 y≤3270）→ 新会话 DRC `passed/0` + 并查集 44 网单连通；Gerber 15 条目仅 GTL/GBL 无 InnerLayer、GKO 0~99.06mm、天线净空区逐层 0 坐标、GBL Copper Areas 16；三件重导 BOM 8997B/网表 90336B(36·198·147·51·44)/Gerber 108399B；**新坑 K87=setTheNumberOfCopperLayers 后 getAllLayers 仍 46 层须回读取数、K88=line.create 自动吸附拆分（1147→1123 非丢线）、K89=同会话长编辑 DRC 脏（104 假 NC）须新开会话、K90=两层收敛靠 preseed 方向+ORDER+复核、K91=并查集跨层同格误判须 DRC 终判、K92=补孔须与同层他网保间距、K93=底层复杂多边形 pour 只落首块**；判「可打样（2 层免费打样口径）」、残留如实列；skill 升 v2.9.3）
- 两层板定稿 v11 布线收口反哺：`references/70_两层板定稿v11布线收口实录.md`（TASK-080 16:22 断点收口：v11 副本 2 层 2500×1900mil 框内 36 件 207 焊盘、router15 54 网全通 2005 线/87 孔/2 覆铜；跑现成补丁 `patch_gnd6.js` 删 6 线+1 孔（J1 定位槽边 +5V L2 线右移 x=1166、MK1 pin9→pin6 顶层环线、J1 两 GND 焊盘各加 via 落底层主覆铜、R2 环路重布、J2.10 via 移至 (166,1000)）+ 加 6 线+3 孔 + rebuild 2 覆铜 + save → **关会话重开新会话 DRC `passed/0`**（v11 副本与仓库工程各测一次）→ 终验 36 件/207 焊盘/2006 线/89 孔/54 网 0 单脚网/焊盘 bbox 全入框/天线净空区 x820~1600·y1862~1900 逐项 0 命中/ERC 209 全非电气（208 OBJECTOUTSIDESHEET+1 ATTRMATCHCODE）/三件重导（BOM 8998B、Netlist 91519B、Gerber 152478B 15 条目无 InnerLayer、GKO 63.5×48.26mm）→ 同步仓库逐文件 md5 一致（旧版备份 `_route15/repo_backup_before_sync/`）；**新坑 K94=DRC NoConnection 是 free item 检查（只报孤立线/区/填充，焊盘过孔永不单独报）、K95=Slot Region 自动生成不可改只能避让（槽间距 1.1811mm）、K96=rebuild 后覆铜岛形状会变须新会话 DRC 实测、K97=headless 只留单会话+清场分块+invoke 60s 预算**；判「可打样（2 层免费打样口径）」、残留如实列；skill 升 v2.9.4）
- v12 全板内置 45° 自动布线 + 音频器件补建反哺：`references/71_v12全板内置45度自动布线实录.md`（TASK-081：用户「复制一份上一版 + 这份按行业标准重画走线 + 加麦克风和话筒（澄清=只要 1 个麦克风 + 耳机效果器件）」→ v11 存档（AIGlasses_v11 + _v11_final_backup + 仓库 HEAD cb62c81）→ v12 副本原理图加 U6 MAX98357AETE+T(I2S D 类功放 3.2W) / J5 PH2.0-2P 喇叭座 / R9 680k SD_MODE 上拉 / C10 10uF / C11 100nF（+27 焊盘、+SPK_P/SPK_N/SPK_SD 三网），MK1 INMP441 单麦沿用；自研 Python 45° A* 两次 7/9 未连后改用官方 `startAutoRouting`（45° + remove + COMPLETION，12 分钟从 0 到 100% 布通，轮询 `getAutoJobStatus` 传字符串 jobId）；自动布线不认天线净空 → `pcb_PrimitiveRegion.create(12, rect[820..1600,1862..1900], [5,6,7])` + 删两网 + keep 模式 RoutingNets 局部重布（23s）；区域含 rule 2 会 DRC 报 Device 冲突故去掉；终验 41 件 234 焊盘 / 57 网 0 单脚网 / 662 线 65 孔 / 线宽按网络类 5~20mil / 全 H·V·45° / 净空区 0 / 新会话 DRC passed 0 / ERC 234 全非电气 / 网表 225 脚 / 三件重导 BOM 9245B·Netlist 102820B·Gerber 150487B 15 条目无 InnerLayer；新坑 K98~K104；判「可打样（2 层）」；skill 升 v2.10.0）
- v13 小改 + 局部 keep 重布 0 线反哺：`references/72_v13小改全板45度重布与局部keep重布0线实录.md`（TASK-082：用户「还没下单，按推荐方案小改 + 走线不要绕线更工整 + 重导网表文件2.tel」→ v13 原理图小改 U5→ME6217C33M5G 800mA（replace 被拒 REPLACE_REJECTED=K83 复现→remove+add+全量重绑）、VBAT 经 R12/R13 100k 分压→BATT_ADC(J3.12/U1.15)+C12 100nF、CHRG→J3.5/U1.13、STDBY→J3.6/U1.14（R10/R11 10k 上拉，占 GPIO19/20）、SW3 SS-12F44 串 BAT_RAW→VBAT、MK2 INMP441 并 MIC_SCK/SD/WS（L/R=+3V3 反声道）→ 48 器件 259 焊盘 56 网 0 单脚网；清场 648 线 → startAutoRouting remove 45° 约 22 分钟 completed（autoroute-1，23:10:29）→ 新件摆位/修补 + 重建 2 块 GND 覆铜 → state5 817 线 DRC passed/0；**K105**——对 SPK_SD 做局部 `keep`+`RoutingNets:['SPK_SD']` 重布（autoroute-2）返回 completed 但回读 0 线 0 孔（删前 10 线 2 孔），且期间引擎对其它网另增 6 段（VBAT+1/+3V3+3/IO41+2），按备份几何恢复 10 线 2 孔 + rebuild 覆铜 → 终态 823 线 78 孔（H256·V208·45°359·other 0，总长 91594mil）/ 2 块 GND 覆铜 / 新会话 DRC passed/0 / ERC 262 warn 全非电气 0 error / 三件重导 BOM 9447B·Netlist 116228B·Gerber 176078B + 网表文件2.tel 53104B（Protel2，48 器件 56 网）；判「可打样（2 层）」口径、残留如实列；skill 升 v2.10.1）
- 四角补装安装孔 + 腾角改造反哺：`references/73_四角补装M2安装孔腾角改造与局部9网keep重布实录.md`（TASK-084：用户「图纸怎么只有一个螺丝」→ 实地核 v13 五处仅 H1 `C9900004684`/`TH_BD4.0-D2.0`/PTH 2.5mm/焊盘 4.5mm/悬空@(370,135) →「补吧，按四角各补 1 个，别只留 H1」→ 5mil 网格扫描四角全被器件/走线占满 → 用户拍板「腾角改造（推荐）」：LCD1 (2080,1800)→(1920,1800) 左移 160mil、J4 (2280,240)→(1935,185,90°) 旋 90° 移底边 + Schematic2 `sch_SourcePrimitiveComponent.add` 加 H2(370,1765)/H3(2350,150)/H4(2360,1790) → `importChanges(undefined,true)` 同步 51 器件 262 焊盘 → 首摆 DRC 56（SS41+NC15）→ 删受影响 9 网全部铜（100 线 11 孔，722 线 67 孔，DRC29）→ 修 J4/H3 落点至 0 Safe Spacing/28 NC → `startAutoRouting` keep + RoutingNets 9 网（autoroute-1，约 50 秒 completed）→ 同会话 842 线、新会话 **841 线 78 孔 2 覆铜 51 器件 262 焊盘 DRC passed/0** / ERC Schematic1 0、Schematic2 263 全非电气 0 error（CHECKFLOATPIN 1 组 3 脚=H2~H4 悬空）/ Gerber 15 条目无 InnerLayer、PTH 2.5mm 钻 4 个、GKO 63.5×48.26mm / 三件重导 BOM 9455B·Netlist 119951B·Gerber 177903B + 网表文件3.tel 54757B（Protel2 51 器件 56 网，H1~H4 悬空）/ **K106** 已布板补孔须净空扫描+腾角挪件+删受影响网全部铜+多网 keep 重布+新会话复核，同会话线数≠新会话；残留 H2~H4 非严格镜像对称、ERC 悬空警告、改造动 9 网、下单付款签字实物核对须本人；skill 升 v2.10.2）
- 插座插拔空间评估与腾空间改造反哺：`references/74_两个PH2.0插座插拔空间评估与腾空间局部6网keep重布实录.md`（TASK-085：用户「图上有两个插座，插座周围有东西，这个到时候好插吗？不好插是否需要调整？」→ 实测两颗 PH2.0-2PWB 卧贴插座：J4 (1935,185,90°) 距 H3 铜柱焊盘约 70mil 会被 M2 螺丝头挡、J5 (620,840,0°) 正上方被 R12/R13/VBAT 走线/C10/C11 占；虽 v14 DRC passed/0 但装配插拔空间不足 → 选项「两个都调（推荐）」获用户拍板 → `pcb_PrimitiveComponent.modify` 挪件：J4→(2040,210,0°) 开口朝板底边、J5→(525,840,180°) 开口朝上、R12→(710,1230) 腾走廊（R13 不动）；试排 moveA/B/C，moveC 后 DRC 20（SS8+NC12）→ 删受影响 6 网全部铜（BAT_RAW 15线2孔/BAT_NEG 13线2孔/SPK_P 9线/SPK_N 9线/VBAT 49线8孔/BATT_ADC 15线3孔=110 线 15 孔 → 731 线 63 孔 2 覆铜，DRC 28 全 No Connection、0 SS）→ `startAutoRouting` keep + RoutingNets 6 网（autoroute-1，06:02:14 启动、06:03:34 completed 100，约 75~80 秒）→ 六网恢复 120 线 13 孔，其余网 731→733（+2 引擎附带）→ 同会话 853 线 76 孔 DRC 0 vs **新会话 852 线 76 孔 2 覆铜 DRC passed/0**、51 器件 262 焊盘、H1~H4 不变 / 原理图两页与 v14 逐字节一致（ERC 沿 v14：Schematic1 0、Schematic2 263 全非电气 0 error）/ Gerber 15 条目无 InnerLayer、PTH 2.5mm 4 孔、过孔钻 T01 2+T02 74=76 孔 / 三件重导 BOM 9454B·Netlist 119951B·Gerber 174854B + 网表文件4.tel 54757B（与 网表文件3.tel md5 相同 `f6db0959…`，挪件不改网表连接）/ **K107** DRC=0 不等于能插拔（须按封装机械尺寸+插入走廊评估）、挪件后先 DRC 再整网删铜+多网 keep 重布、新会话复核；残留 3/4.tel 并存、落地与口头描述偏差（R12/R13 未左移）、纸面评估未实插、下单付款签字实物核对须本人；skill 升 v2.10.3）
- 布局评审先行与布线质量复核反哺：`references/75_布局评审先行与布线质量复核实录.md`（TASK-086：用户立规「先确定摆放位置是否合理（USB/天线/插座及未列项）→ 改好定稿 → 再布线、不绕线/不拧麻花/无直角、一次审全不想到一点改整套」→ v15 只读审查（DRC passed/0 但 SPK_SD 3.73×/UART_TXD 2.16×/VBAT 1.95×/CAM_HREF 1.75×/BAT_RAW 1.69×/CAM_D6 1.63× 绕线；R13 仍挡 J5 走廊、R12 压 11mil；H1/H2 焊环旁 6.1~9.1mil；电源 8.84~10mil；4 处 stub+11 段 <1mil；C8–U5 13.8mil；铺铜 0.36mm/走线 0.61mm）→ 对照吴工副屏（先接口→主控/晶振/去耦→其余→再布线；DRC 后查丝印 49+128 处/钢网 4 处；Gerber+钻孔独立算连通）与 FOC 驱动板（冻结四张设计表→网表核对→才 PCB；重开会话核铜连通；按 C 号查当日库存）→ 新增常驻节「布局评审先行与布线质量规范」+ 门禁 28/29 + K108~K110；本轮不改板，v15 仍最新工作副本）
- 可运行脚本：`scripts/run_workflow.sh`（入口，支持传 .eprj3 文件或工程目录）、`scripts/run_workflow.js`、`scripts/erc_drc_check.js`、`scripts/export_fab.js`、三个 `test_0*.sh`

> 每份 `references/*.md` 均为"权威源锚点 + 逐字正文副本"，脱离仓库可独立加载；在仓库内按 `references/00_来源与版本清单.md` 的核对命令可逐字节验明出处。来源 commit `c7c9f1a`；docs/40~43 四份源当时尚未提交，锚点已如实标注。
