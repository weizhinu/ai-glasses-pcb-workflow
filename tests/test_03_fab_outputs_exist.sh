#!/usr/bin/env bash
# ============================================================================
# 测试 3：制造文件完整导出（交付类）—— 可运行 + 真跑留证
# ----------------------------------------------------------------------------
# 【安装步骤】装嘉立创EDA专业版 V4.1.70+、lceda-pro CLI 加入 PATH，Git Bash 运行。
# 【运行命令】bash tests/test_03_fab_outputs_exist.sh <sessionId> [exportDir]
#             sessionId 由 test_01 的 open 返回；exportDir 默认仓库根目录 exports/。
#             导出用独立 CLI 会话（勿用 origin:user 会话），脚本经 invoke 真实导出。
# 【预期结果】invoke 顶层 ok:true + value.ok:true（三件 getXxxFile 均 got 且 saved）；
#             exports/ 下 BOM.xlsx / Netlist.net / Gerber.zip 存在且非空 → 打印 [PASS] 退出 0。
# 【成立条件】工程已生成 PCB；测试2 DRC 通过；exportDir 父目录存在且可写；
#             路径用正斜杠绝对路径（saveFileToFileSystem 要求，见 doc api 实证）。
# 【失败处理】退出码 1=[FAIL]（导出或落盘失败）；退出码 2=[待核实]（前置不满足）。
#             saved:false 查父目录/写权限/路径斜杠；文件存在 != 可打样，仍按 docs/04 人工核对。
# 【出处】API 由 2026-12-14 `lceda-pro doc api` 实证：getBomFile / getNetlistFile /
#         getGerberFile / SYS_FileSystem.saveFileToFileSystem(uri, fileData)；
#         落盘文件名与判定见配套 export_fab.js；工具链实证见 docs/06 §1.1（Gerber 4327B/BOM/网表）。
# ============================================================================
set -u
SESSION="${1:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
EXPORT_DIR="${2:-$REPO/exports}"
JS="$HERE/export_fab.js"

if ! command -v lceda-pro >/dev/null 2>&1; then
  echo "[待核实] lceda-pro 不在 PATH，请先配置 CLI。"; exit 2
fi
if [ -z "$SESSION" ] || [ "$SESSION" = "<sessionId>" ]; then
  echo "[待核实] 未提供 sessionId。用法：bash tests/test_03_fab_outputs_exist.sh <sessionId> [exportDir]"; exit 2
fi
if [ ! -f "$JS" ]; then echo "[待核实] 缺少配套 $JS"; exit 2; fi

mkdir -p "$EXPORT_DIR"
# 转成正斜杠绝对路径（Windows Git Bash），saveFileToFileSystem 要求正斜杠完整路径
EXPORT_WIN="$(cd "$EXPORT_DIR" && pwd -W 2>/dev/null)"
[ -z "$EXPORT_WIN" ] && EXPORT_WIN="$(cd "$EXPORT_DIR" && pwd)"
EXPORT_WIN="$(echo "$EXPORT_WIN" | sed 's|\\|/|g')"
OUTDIR="$EXPORT_WIN/"
ARGS="$(python -c 'import sys,json; print(json.dumps({"outDir":sys.argv[1]}, ensure_ascii=False))' "$OUTDIR")"
echo "导出目录：$OUTDIR"

echo "--- invoke: $JS (session=$SESSION) ---"
RAW="$(lceda-pro invoke --session "$SESSION" --code-file "$JS" --args "$ARGS" --timeout 120000 2>&1)"
echo "$RAW"
CLEAN="$(echo "$RAW" | grep -v 'NODE_OPTION\|libpng warning' | python -c 'import sys; print(next((l.strip() for l in sys.stdin if l.strip().startswith("{")), ""))')"
BUSINESS_OK="$(echo "$CLEAN" | python -c '
import sys, json
try:
    d = json.load(sys.stdin)
    print("TOP_OK" if d.get("ok") is True else "TOP_FAIL")
    v = d.get("value") or {}
    print("BIZ_OK" if v.get("ok") is True else "BIZ_FAIL")
except Exception:
    print("PARSE_FAIL")
' 2>/dev/null)"
if ! echo "$BUSINESS_OK" | grep -q 'TOP_OK'; then
  echo "[FAIL] invoke 顶层 ok 非 true（JS 执行异常），见上方 error。"; exit 1
fi
if ! echo "$BUSINESS_OK" | grep -q 'BIZ_OK'; then
  echo "[FAIL] value.ok 非 true，导出未完成，见 value.exports[].err。"; exit 1
fi

# 落盘存在性 + 非空复核
echo "--- 检查 $EXPORT_DIR 制造文件 ---"
missing=0
check() {
  local f="$1" label="$2"
  if [ -s "$EXPORT_DIR/$f" ]; then echo "[OK] $label ($f, $(wc -c < "$EXPORT_DIR/$f") bytes)"
  else echo "[MISS] $label ($f)"; missing=1; fi
}
check 'BOM.xlsx' 'BOM'
check 'Netlist.net' '网表'
check 'Gerber.zip' 'Gerber'
if [ "$missing" -eq 0 ]; then
  echo "[PASS] 三件制造文件已真实导出且非空。文件存在 != 可打样，打样前按 docs/04 人工核对。"
else
  echo "[FAIL] 制造文件不齐全；先确认导出成功与实际文件名。"; exit 1
fi
