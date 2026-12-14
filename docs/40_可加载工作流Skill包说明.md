# 40 可加载工作流 Skill 包说明（TASK-055 · 报名审核整改①）

> 建立：2026-12-14 16:4x（执行窗口，TASK-055）。本文说明本次新建的 `skill/` 可加载工作流包——它回应报名审核意见中"独立执行入口不清、要明确可加载的工作流"一条。
> 权威口径：审核意见原文见 `../报名填写底稿.md` §三·补（工作区外，项目根）；工作流方法论主文档 `docs/14`；CLI 卡点 `docs/06` K1~K5；生成定案见 `docs/31/32`（CLI 逐图元）。
> 边界：本单只新建 `skill/` 与本文 docs/40；不碰权威指南/README/docs/01~39；不 git 写、不外发、不代拍板、不伪造。

## 1. 为什么建这个包（审核驱动）

报名审核意见原文（节选）：

> 「交付偏提示词、工程与文档，**独立执行入口和跨板能力不清**。阶段验收建议：**明确可加载的工作流**，给眼镜板以外工程执行同一改版，记录网表差异及失败处置。仅依据本版报名材料初审，申报的测试结果未经独立复现。」

判定：不是文字润色，是补实证产物。审核的四条意见拆成轮16三单整改：

| # | 审核要求 | 整改产物 | 本单（TASK-055）是否解决 |
|---|---|---|---|
| ① | 明确可加载的工作流 / 独立执行入口不清 | `skill/`（SKILL.md + references + scripts + 安装说明）+ 本文 | ✅ **本单解决** |
| ② | 跨板能力不清 → 眼镜板以外工程执行同一改版 | 555 跨板工程 + docs/41（TASK-056） | ⏳ 另单，本单不覆盖 |
| ③ | 记录网表差异及失败处置 | docs/41 差异表 + 失败处置表（TASK-056） | ⏳ 另单，本单不覆盖 |
| ④ | 申报测试结果未经独立复现 | docs/42 全新会话复现证据链（TASK-057） | ⏳ 另单，本单不覆盖 |

> 本单只完成①，不冒充②③④已完成；本人重新提交须等三单全✅。

## 2. Skill 包结构（本次新建）

```
skill/
├── SKILL.md              工作流本体：frontmatter(name/description/触发词) + 八阶段 + 红线 + 指针清单
├── 安装说明.md            装进 WorkBuddy、触发说法、预期产物、AI-人分工、已知边界
├── references/           21 份内嵌正文副本（17 docs + 4 prompts，逐字复制＋权威源锚点，脱离仓库可用）
│   ├── 00_来源与版本清单.md → 21 份副本的源路径/源commit/核对命令对照表
│   ├── p00~p03.md         → prompts/ 四份提示词正文副本
│   ├── 01/02/04/06/09/10/12/13/14/26/31/32/33/40/41/42/43.md → docs/ 对应权威文档正文副本
├── scripts/
│   ├── run_workflow.sh   独立执行入口：doctor→open --path --headless→导出→网表回读→destroy
│   └── run_workflow.js   会话内编排：getCurrentProjectInfo→waitForReady→逐PCB导出→业务门禁
└── (docs/40 本文，在仓库 docs/ 下)
```

- `SKILL.md` frontmatter 含 `name: wish-hardware-workflow`、`description`（写清"装上即可用一句话驱动许愿式硬件开发工作流"）、触发说法、`version`/`author`/`agent_created`。
- **独立执行入口**：`description` 明列触发说法（"用许愿式工作流做一块 XX 板""按项目工作流改版 XX 工程""一句话生成最小系统并验收"等），装上后说人话即触发，无需记命令——这正是审核要的"独立执行入口"。
- **内嵌正文副本（方案 C，TASK-059 更新）**：`references/*.md` 每份 = 权威源锚点块（源路径 + 源 commit `c7c9f1a`）+ 逐字复制的权威正文，脱离仓库单独取用 Skill 亦可完整加载，防评委跨环境测试时指针失效；仓库内按 `references/00_来源与版本清单.md` 的 `git show` 命令可逐字节验明出处。正文一字不改（含 docs/14 第27行旧口径，其作废声明在 SKILL.md 阶段④）。docs/40~43 四份源截至 c7c9f1a 尚未提交，锚点已如实标注、不虚写源 commit。动机：评委可能单独取 `skill/` 跨环境测试，指针方案在那种场景下会失效，方案 C 以自含正文消除该风险。

> **版本口径声明（TASK-059）**：本文 §4~§8 中"证据指针""17 指针目标""`references/14.md` 指向"等表述，均为 16:4x 建包当时（TASK-055，指针方案）的历史实证记录，按任务书保留原样不改；**当前生效口径以本节方案 C 与 `SKILL.md` 为准**——`references/` 已是 21 份内嵌正文副本（附权威源锚点），"指向"关系改为"逐字副本 + git show 核验"，不再依赖仓库 `docs/` 现场指针。

## 3. 生成口径修正（关键，防评委复现露馅）

`docs/14` 第27行旧表述「电路生成靠 GUI 内置 AI」**已证伪、作废**：

- 本机嘉立创 EDA 4.1.128 菜单实测**无** NL→电路生成入口（用户现场翻遍文件/视图/工具/高级菜单+扩展管理器确认，见工作记忆与 docs 路线纠错记录）。
- CLI 全库搜 `AI/生成/许愿` `total=0`（`docs/06` K1 实证）——没有单一自然语言→电路 API。
- **定案**：生成走**路线 B：CLI 逐图元**（`createProject`+`openProject`+`createBoard` 建工程，Source 系列 `sch_SourcePrimitiveComponent.add` 放件，`importChanges(force)` 同步 PCB），已由 TASK-046/047/048 实证落盘（`docs/31/32/33`）。

`SKILL.md` 阶段④已按此写，并显式标注"不得照抄 docs/14 第27行"。报名底稿重新提交清单也要求"确认 SKILL.md 生成口径已修正"——本包已满足。

## 4. 八阶段工作流在 Skill 中的落地

| 阶段 | SKILL.md 写明 | 证据指针 |
|---|---|---|
| ①构想 | 收敛构想、分作品本体vs载体 | p02、14 |
| ②拆指标 | 可判定指标表 | 01 |
| ③选型 | 官方册坐实、不编造 | 02/10/12/26 |
| ④生成 | **CLI 逐图元**（口径已修正） | 06/31、scripts/run_workflow |
| ⑤核对 | ERC/DRC/封装/电平/天线，不硬编码 PASS | 09/04/13、scripts/erc_drc_check |
| ⑥改版 | 增量小步、通用预留 | 33/36、p03 |
| ⑦复验 | 同命令序列真跑、一正一反 | tests/README、p03 |
| ⑧导出 | BOM/网表/Gerber、本人打样 | 32/13、scripts/export_fab |

每阶段统一五要素（输入 / AI 做什么 / 人做什么 / 输出 / 证据），与 `docs/14` 方法论一致但生成口径更新。

## 5. 验收对照（本单逐项）

| 任务书验收项 | 实证 | 判定 |
|---|---|---|
| SKILL.md 有明确 name/description/触发词 | frontmatter 三项齐全，触发说法 5 条 | ✅ |
| 八阶段齐全 | 阶段①~⑧全列，五要素齐 | ✅ |
| 生成口径已修正为 CLI | 阶段④显式纠正 docs/14 旧表述 | ✅ |
| references/scripts 相对路径可用 | 17 指针目标文件逐一核对存在（见 §6 实证） | ✅ |
| 复用 tests 三脚本 | run_workflow.js 同款导出法 + shell 封装真跑入口 | ✅ |
| 不硬编码 PASS/不伪造/不代拍板 | 脚本业务结论看 `value`+磁盘产物；红线节写死 | ✅ |
| 不碰权威文档/不 git 写 | 只新建 skill/ 与 docs/40；HEAD 未变 | ✅ |

## 6. 实证记录（只读核对出处）

- CLI 版本与连通：`doctor` 实测 `ok:true`、`connected/versionMatch/resultChannel` 全 true，bridge=4.1.128.eafc08c8（2026-12-14 16:4x 现场）。
- API 签名：`doc api --class-name DMT_Project --method-name openProject` 返回 `params:[{name:projectUuid,required:true}]`；`PCB_ManufactureData.getNetlistFile(fileName, netlistType)` 枚举含 `JLCEDA`——脚本按实查签名写，不猜参数。
- 网表真实格式：`exports/ESP32S3_MinSystem_Netlist.net` 为 JSON，`components` 为对象且非空（脚本回读据此判 K3）。
- 指针目标：17 个 `references/*.md` 指向的 `../../prompts/` 4 份、`../../docs/` 13 份均存在（构建时逐文件核对）。
- 产物落地：`skill/` 与本文仅本地新增，**未 git commit/push**（守红线、不外发）。

## 7. 残留风险与移交

- `run_workflow.sh` 接受 `.eprj3` 工程路径，内部 `open --path --headless` 开工程 + `getCurrentProjectInfo()` 取 UUID（均 doc api / open --help 实证）。**本单已真跑全链验证 PASS**（见下节 §8），不冒充未跑。
- 真跑中修正两处实证坑：①工程树首轮 `waitForReady=false`、需延时重试（实测第2~3轮才 true）；②工程内多块 PCB 时 PCB1 网表空（components=0）、PCB2 非空（18），脚本改为遍历选非空板导出，避免误选空板误判 K3。两处均已修复并复跑通过。
- `references/14.md` 指向的 docs/14 第27行旧表述仍留在权威文档正文（历史取证记录、不在本单改动范围）；已在指针与本包显式标注作废，评委按 Skill 口径复现不会踩坑。
- 本单只解决审核意见①；②③④待 TASK-056/057 完成后本人方可重新提交报名（防二次虚假申报）。
- git 写须用户单次授权；本包与 docs/40 提交与否待拍板。

## 8. 入口脚本真跑实证（2026-12-14 16:4x，本窗口）

为兑现"独立执行入口真实可跑"，本窗口用仓库现有 `projects/esp32s3_min_system/esp32s3_min_system.eprj3` 实跑 `bash skill/scripts/run_workflow.sh <工程> /tmp/skill_verify_export`（导出到临时目录，**未污染仓库 exports/**），逐项真实返回：

| 步 | 实证返回 |
|---|---|
| doctor | `ok:true`，connected/versionMatch/resultChannel 全 true，bridge=4.1.128.eafc08c8 |
| open --path --headless | `ok:true`，sessionId=f06e3b31…，path 正确、headless:true |
| 工程树 waitForReady | 首轮 false → 第 3 轮 true（实证坑①，已修为循环重试） |
| getCurrentProjectInfo | uuid=39ee5af6…、name=/ESP32最小系统demo_ |
| 选板 | PCB1 components=0、PCB2 components=18 → 选 PCB2（实证坑②，已修为遍历选非空板） |
| 导出 | BOM 7743B / Netlist 43727B / Gerber 29157B，三件 `got:true`+`saved:true` |
| 网表回读 | shell 侧 python 解析 `components` = NONEMPTY |
| session destroy | status:closed；自建会话回收，未碰用户会话 |
| 结论 | **[PASS]** 全链跑通、退出 0；临时目录与 probe 脚本已清理 |

- 期间一次 invoke 遇 `SERVER_SHUTTING_DOWN`（并发窗口操作导致服务端瞬时关闭），非脚本缺陷；服务端恢复后复跑即 PASS，如实记录不掩盖。
- 本实证与 TASK-057（全新会话独立复现证据链）同源但**不抢其地盘**：本单只验证"入口脚本可跑"，057 的完整证据链（命令+返回+产物+时间戳+与首次执行对比）另单产出。
- 产物落地：`skill/` 与 docs/40/41/… 仅本地新增，**未 git commit/push**（守红线）。
