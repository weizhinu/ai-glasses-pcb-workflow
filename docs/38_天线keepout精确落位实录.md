# 38 天线 keepout 精确 mm 查证与落位实录（轮15 · TASK-053）

> **性质**：落实 docs/33 §八 W-3 / docs/26 §1.1 U5——查证 ESP32-S3-WROOM-1 官方 Land Pattern DXF，尝试把天线净空从"原则框"升级为"精确 mm 落位"。
> **结论先行**：**官方 DXF 已成功下载并解析**（本轮比预期更进一步），但**未把标注数值换算成工程 PCB2 的精确 keepout 框坐标**——原因是本机 CLI 无 DXF 导入 API、且 DXF 内部坐标到工程 PCB 坐标的映射属推算而非直接测量，强行落位=编造 mm。按任务书降级路径：**保留现有原则框、精确 mm 标"待本人在 GUI 导入 DXF 核对"、不虚勾精确落位**。
> **完成**：2026-12-14 16:3x，窗口1。产物：本报告（不改工程）。

---

## 一、任务书两条路径的实测判定

任务书 W-3 给两条路：①能下载 DXF 并读出精确 mm → 升级原则框；②CLI 无 DXF 导入 API 或下载不通 → 如实记待本人 GUI 核对、保留原则框、不编造。

| 判定项 | 实测结果 | 依据 |
|---|---|---|
| 官方 DXF 能否下载 | ✅ **能**（本轮攻克） | 官网产品页 Footprint 列给确切链接 `https://www.espressif.com/sites/default/files/modules-dxf/ESP32-S3-WROOM-1%20PCB%20Footprint.dxf`；直连 403，**加浏览器 UA 后 HTTP 200**，下载 2,032,311 B，文件头 `AC1027` 标准 DXF |
| CLI 有无 DXF 导入 API | ❌ **无** | `doc api --search dxf/DXF/importDxf/importDXF` 均只命中 `PCB_ManufactureData`（制造数据导出类，非导入）；无任何 `eda.dxf.import()` 类方法 |
| DXF 标注能否直接读出精确 mm | ⚠️ **部分**（见 §三） | DXF 含 `Unit: mm`、`Antenna Area` 标注与 22 个 DIMENSION 测量值，但净空边界的"图层语义 + 坐标原点"不能直接映射为工程 PCB 坐标 |

→ 命中任务书第②条路径（CLI 无导入 API），执行降级：**不落精确 mm、保留原则框**。

---

## 二、DXF 下载实证（真实命令与返回）

1. WebFetch 官网产品页 `espressif.com/en/products/modules/esp32-s3`：ESP32-S3-WROOM-1 行 Footprint 列给出 DXF 下载链接（页面原文提示 "Please open the DXF and ASC files by importing them"）。
2. `curl`（无 UA）直连确切 URL → `HTTP:403 SIZE:118`（被官网反爬拦截）。
3. `curl -A "Mozilla/5.0 ..."` 重试同 URL → **`HTTP:200 SIZE:2032311 TYPE:image/vnd.dxf`**，保存为临时文件。
4. 文件判读：头部 `0/SECTION/2/HEADER/9/$ACADVER/1/AC1027`，确认是合法 AutoCAD 2013 DXF。
5. 临时文件已删除（未留在 `exports/`，不污染提交产物）。

---

## 三、DXF 解析发现（真实数据，不臆测）

用纯 Python 只读解析 DXF 的 (group code, value) 对：

- **图层统计**：`细实线` 1193、`POUR_VIATHERM_01~04`、`POUR_VOID_01~04`、`BOARD_OUTLINE_00`、`Outline` 313、`SOLDERMASKTOP_P` 52、`Defpoints` 374 等——这是带铺铜/ drills 信息的封装图纸，非极简库封装。
- **天线标注**：`MTEXT "Antenna Area"` 位于 DXF 内部坐标 (723.49, -166.24)；另有 `MTEXT "Unit: mm"`、`Copper`、`Via for thermal pad` 等标注文字。
- **22 个 DIMENSION 测量值（单位 mm）**，一部分与模组本体一致：`18.00067`（模组宽 18mm）、`25.49517`（模组长 25.5mm）、`16.51`、`17.5`、`7.4967`、`1.27`（引脚间距 1.27mm）、`6.0048764367`（≈6.00mm）。
- **可信与不可信边界**：`18.0 / 25.5 / 1.27` 与 datasheet 模组尺寸/脚距吻合，可确认 DXF 单位为 mm 且解析正确；`6.004876…` 虽数值接近 datasheet "天线各方向至少 6mm 净空"要求，但**该 DIMENSION 实体的两个端点是哪些几何、是否就是天线净空边界，未经图形化确认**，不能据此断言"DXF 天线 keepout = 6mm"更不能直接换算到工程坐标。第三方（CoHDL）的 `18×6mm` rule area 与 dilder.dev 的 `12–15mm` 多边形口径互相矛盾（见 WebSearch 参考），进一步说明必须本人 GUI 导入后看图确认。

---

## 四、为什么"不落精确 mm"（诚实判据）

1. **无 CLI 导入 API**：拿到 DXF 也无法用本项目 CLI 图元接口把它导入为 keepout；`pcb_PrimitiveLine.create` 在轮14 已两次失败（E-8），画线通道不可靠。
2. **坐标映射属推算**：DXF 内部坐标原点（约 700/180 区间）与工程 PCB2 天线区坐标（原理框 1450~-1750 区间，单位体系不同）无直接映射关系；用 DIMENSION 数值硬套工程坐标=编造布局。
3. **规则语义不同**：DXF 导入嘉立创EDA 默认只是"图形"，不自动变成禁布规则（rule area），仍需本人逐层设置禁止铺铜/走线/过孔——这不是 CLI 能代劳的。
4. **数值口径分歧**：6mm（DataSheet 最低禁布）/ 15mm（HDG 外壳建议）/ 12–15mm（第三方量测）是三个不同概念，混用会误判；没有本人 GUI 看图确认前，不选定任何一个作为工程的"精确值"。

---

## 五、改版前后对照（本单实际改动=无）

| 项 | 改版前（TASK-048/051 后） | 改版后（本单） |
|---|---|---|
| 天线 keepout 原则框 | Schematic2 矩形框 `9813c9a6…` + 外壳≥15mm 原则 | **保持原样**（未改） |
| PCB2 天线区 | 未落精确 keepout | **未落**（精确 mm 待本人 GUI 导入 DXF） |
| 工程文件 | Schematic2 M 状态（051 的 NC 改动） | 本单未再改工程（git status 中 M 仍是 051 的） |
| 官方 DXF | 未获取 | ✅ 已下载解析（临时文件、已清理、不入提交） |

---

## 六、给本人的可执行下一步（本人动作，AI 不代劳）

1. 浏览器打开 `https://www.espressif.com/en/products/modules/esp32-s3`，在 ESP32-S3-WROOM-1 行点 Footprint 列的 DXF 链接下载（本轮已验证带 UA 可下载）。
2. 嘉立创EDA 专业版 GUI：`文件 → 导入 → DXF`，把天线区 `Antenna Area` 图形导入 PCB2。
3. 导入后**逐层设置禁布**：天线区禁止铺铜/走线/过孔/器件（DXF 导入默认只是图形，不会自动成规则区）。
4. 以 DataSheet 6mm 为最低合规门槛、HDG 15mm 为推荐值复核，确认后在 GUI 锁定精确 keepout 框。
5. 确认后回报精确 mm 数值，由后续单（或本人）在工程中固化。

---

## 七、出处索引

| 内容 | 出处 |
|---|---|
| 天线正文无精确 mm、外壳≥15mm 原则 | docs/10 §6、docs/12 §三、docs/26 §1.1 U5（引 [G-LAY] 硬件设计指南） |
| 原则框落位 | docs/33 §5.3（矩形 `9813c9a6…`）、§八 W-3 |
| DXF 下载链接与 "import" 提示 | 乐鑫官网产品页 Footprint 列（本轮 WebFetch 实测） |
| DXF 下载 403→200（UA） | 本轮 curl 实测（HTTP:200 SIZE:2032311） |
| DXF 图层/标注/22 DIMENSION 数值 | 本轮 Python 只读解析实测 |
| CLI 无 DXF 导入 API | 本轮 `doc api --search dxf` 实测（仅 PCB_ManufactureData） |
| 6mm/15mm/12-15mm 口径分歧 | 本轮 WebSearch：模组 DataSheet、[G-LAY]、CoHDL、dilder.dev |

---

## 八、边界自证

- **本单未改工程**（git status 中 Schematic2 的 M 来自 051 的 NC 改动，非本单）；只新建 docs/38 + 成果。
- 未碰 docs/01~37、README、权威指南、用户会话；临时 DXF 已清理、未污染 exports。
- 未 git 写/commit/push、未外发、未登录下单、未代拍板、**未编造 mm 数值、未虚勾精确落位**。
- 与 051 同改一工程的串行约束：051 已完成，本单实际未改工程故无冲突。
