#!/usr/bin/env bash
# skill/scripts/run_workflow.sh —— 许愿式硬件开发工作流「独立执行入口」shell 封装
# ---------------------------------------------------------------------------
# 【做什么】一条命令串起：doctor 自检 → open --path --headless 开工程 →
#           invoke 编排（取当前工程 UUID→等待工程树→导出 BOM/网表/Gerber→业务门禁）
#           → 回读网表 components 非空 → 会话 --destroy 回收。
# 【运行命令】bash skill/scripts/run_workflow.sh <工程目录/eprj3路径> [exportDir]
#             例：bash skill/scripts/run_workflow.sh projects/esp32s3_min_system/esp32s3_min_system.eprj3
#             exportDir 默认仓库 exports/。
# 【成立条件】嘉立创 EDA 专业版 4.1.128 + lceda-pro CLI（完整路径见 CLI 变量）；工程路径是 .eprj3 文件夹。
# 【预期】doctor 三 true + 顶层 ok:true + value.ok:true + 网表 components 非空 + 三件磁盘文件非空 → [PASS] 退出 0。
# 【失败】退出 1=[FAIL]（业务未通过）；退出 2=[待核实]（前置/路径/参数不满足）。
# 【红线】只导出不改电路；不 git 写；自建会话 destroy 回收、绝不碰 origin:user 用户会话；
#         文件存在 ≠ 可打样，ERC/DRC/封装/电平/天线仍按 references/09、04 人工核对。
# 【出处】open --path/--headless 由 `lceda-pro open --help` 实证；API 签名 2026-12-14 `doc api` 实查
#         （getCurrentProjectInfo/waitForReady/getBomFile/getNetlistFile/getGerberFile/saveFileToFileSystem）；
#         复用 tests/export_fab.js 同款导出法；卡点 K1~K5 见 references/06；网表 components 空=K3。
# ---------------------------------------------------------------------------
set -u
# CLI 路径：优先环境变量 LCEDA_CLI，默认 D:/lceda-pro/lceda-pro.exe（付费用户改这一处或其机器设环境变量即可）
CLI="${LCEDA_CLI:-D:/lceda-pro/lceda-pro.exe}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"   # 自包含包：skill/ 的上一级即包根，exports 落包内
JS="$HERE/run_workflow.js"
PROJ="${1:-}"
EXPORT_DIR="${2:-$REPO/exports}"

if [ ! -f "$CLI" ]; then echo "[待核实] 找不到 CLI：$CLI（改本脚本 CLI 变量）"; exit 2; fi
if [ -z "$PROJ" ] || [ "$PROJ" = "<工程路径>" ]; then
  echo "[待核实] 未提供工程路径。用法：bash run_workflow.sh <.eprj3文件或工程目录> [exportDir]"; exit 2
fi
# 支持两种入参：①直接给 .eprj3 文件 ②给工程目录（自动找里面的 .eprj3 文件）
# 注意：CLI 的 open --path 要的是 .eprj3 文件本身，不是目录（实测传目录报 INVALID_ARGS）。
if [ -d "$PROJ" ]; then
  FOUND="$(find "$PROJ" -maxdepth 2 -name '*.eprj3' -type f 2>/dev/null | head -1)"
  if [ -z "$FOUND" ]; then echo "[待核实] 工程目录内找不到 .eprj3 文件：$PROJ"; exit 2; fi
  PROJ="$FOUND"
  echo "[信息] 由目录解析到工程文件：$PROJ"
elif [ ! -f "$PROJ" ]; then
  echo "[待核实] 工程路径不存在：$PROJ"; exit 2
fi
case "$PROJ" in
  *.eprj3|*.eprj|*.eprj2) ;;
  *) echo "[待核实] 工程文件扩展名不支持：$PROJ（需 .eprj3/.eprj2/.eprj）"; exit 2 ;;
esac
if [ ! -f "$JS" ]; then echo "[待核实] 缺少配套 $JS"; exit 2; fi
mkdir -p "$EXPORT_DIR"

echo "=== 步1 开场自检 doctor ==="
DOC="$("$CLI" doctor 2>&1 | grep -v 'NODE_OPTION\|libpng warning' | grep '^{' | tail -1)"
echo "$DOC"
DOCTOR_OK="$(echo "$DOC" | python -c 'import sys,json
try:
 d=json.load(sys.stdin); v=d.get("value") or {}
 # connected+versionMatch 必真；resultChannel 为 null 时降级警告（实测会波动，不影响 open/invoke 导出）
 print("OK" if d.get("ok") and v.get("connected") and v.get("versionMatch") else "FAIL")
except Exception: print("FAIL")' 2>/dev/null)"
[ "$DOCTOR_OK" != "OK" ] && { echo "[待核实] doctor connected/versionMatch 未全 true，请确认客户端已打开/版本匹配"; exit 2; }
echo "$DOC" | python -c 'import sys,json
try:
 v=(json.load(sys.stdin).get("value") or {})
 if v.get("resultChannel") is None: print("[警告] resultChannel=null（结果通道状态未报）；open/invoke 仍可试，若导出失败再查客户端。")
except Exception: pass' 2>/dev/null

echo "=== 步2 open --path --headless 开工程（独立会话，不碰用户会话）==="
# 此时 PROJ 必为 .eprj3 文件：取所在目录的 Windows 路径 + 文件名（cd 只能对目录做）
PROJ_DIR="$(dirname "$PROJ")"; PROJ_BASE="$(basename "$PROJ")"
PROJ_WIN_DIR="$(cd "$PROJ_DIR" && pwd -W 2>/dev/null)"; [ -z "$PROJ_WIN_DIR" ] && PROJ_WIN_DIR="$(cd "$PROJ_DIR" && pwd)"
PROJ_WIN="$PROJ_WIN_DIR/$PROJ_BASE"
SRAW="$("$CLI" open --path "$PROJ_WIN" --headless 2>&1 | grep -v 'NODE_OPTION\|libpng warning')"
echo "$SRAW"
SID="$(echo "$SRAW" | python -c 'import sys,re,json
s=sys.stdin.read()
for line in reversed(s.splitlines()):
 line=line.strip()
 if line.startswith("{"):
  try:
   d=json.loads(line); v=d.get("value") or {}
   for k in ("sessionId","sid","id"):
    if v.get(k): print(v[k]); sys.exit(0)
   if d.get("sessionId"): print(d["sessionId"]); sys.exit(0)
  except Exception: pass
m=re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", s)
print(m.group(0) if m else "")' 2>/dev/null | head -1)"
if [ -z "$SID" ]; then echo "[待核实] 未解析到 sessionId，检查 open --path 返回"; exit 2; fi
echo "sessionId=$SID"

EXPORT_WIN="$(cd "$EXPORT_DIR" && pwd -W 2>/dev/null)"; [ -z "$EXPORT_WIN" ] && EXPORT_WIN="$(cd "$EXPORT_DIR" && pwd)"
EXPORT_WIN="$(echo "$EXPORT_WIN" | sed 's|\\|/|g')/"
ARGS="$(python -c 'import sys,json; print(json.dumps({"outDir":sys.argv[1]},ensure_ascii=False))' "$EXPORT_WIN")"

echo "=== 步3 invoke 编排：getCurrentProjectInfo→waitForReady→导出→业务门禁 ==="
RAW="$("$CLI" invoke --session "$SID" --code-file "$JS" --args "$ARGS" --timeout 120000 2>&1 | grep -v 'NODE_OPTION\|libpng warning')"
echo "$RAW"
CLEAN="$(echo "$RAW" | grep '^{' | tail -1)"
BIZ="$(echo "$CLEAN" | python -c 'import sys,json
try:
 d=json.load(sys.stdin); v=d.get("value") or {}
 print("TOP_OK" if d.get("ok") is True else "TOP_FAIL")
 print("BIZ_OK" if v.get("ok") is True else "BIZ_FAIL")
 print("UUID=" + str(v.get("projectUuid") or ""))
except Exception: print("PARSE_FAIL")' 2>/dev/null)"

echo "=== 步4 会话回收（destroy）==="
"$CLI" session close --session "$SID" --destroy 2>&1 | grep -v 'NODE_OPTION\|libpng warning' | tail -2

echo "=== 步5 磁盘产物 + 网表 components 回读 ==="
missing=0
for f in BOM.xlsx Netlist.net Gerber.zip; do
  if [ -s "$EXPORT_DIR/$f" ]; then echo "[OK] $f ($(wc -c < "$EXPORT_DIR/$f") bytes)"; else echo "[MISS] $f"; missing=1; fi
done
NET="$EXPORT_DIR/Netlist.net"
if [ -s "$NET" ]; then
  COMP="$(python -c 'import sys,json
try:
 d=json.load(open(sys.argv[1],encoding="utf-8-sig")); c=d.get("components")
 print("NONEMPTY" if isinstance(c,dict) and len(c)>0 else "EMPTY")
except Exception: print("PARSE_FAIL")' "$NET" 2>/dev/null)"
  echo "网表 components: $COMP"
else COMP="MISS"; fi

if echo "$BIZ" | grep -q 'TOP_OK' && echo "$BIZ" | grep -q 'BIZ_OK' && [ "$missing" -eq 0 ] && [ "$COMP" = "NONEMPTY" ]; then
  echo "[PASS] doctor→openProject→导出→网表回读全通过；components 非空=电路已同步。"
  echo "提示：文件存在≠可打样，ERC/DRC/封装/电平/天线按 references/09、04 人工核对。"
  exit 0
else
  echo "[FAIL] 逐项见上：TOP/BIZ=$BIZ，缺失=$missing，components=$COMP。"
  echo "components 空={}=K3（原理图→PCB 未同步）；DRC 未清零按 references/06 K3 处理，不放宽断言。"
  exit 1
fi
