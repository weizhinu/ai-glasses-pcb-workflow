#!/usr/bin/env bash
# ============================================================================
# 测试 2：ERC/DRC 清零（设计质量类）—— 可运行 + 真跑留证
# ----------------------------------------------------------------------------
# 【安装步骤】装嘉立创EDA专业版 V4.1.93+（getDrcResult/checkDetailed 需此版本）、
#             lceda-pro CLI 加入 PATH（本机 D:\lceda-pro\），Git Bash 运行。
# 【运行命令】bash tests/test_02_erc_drc_clean.sh <sessionId>
#             sessionId 由 test_01 的 `lceda-pro open --path <工程.eprj3>` 返回；
#             该会话须先打开并就绪原理图/PCB 文档（脚本内经 API 自动打开）。
# 【预期结果】顶层 ok:true（JS 跑完）+ value.ok:true（业务判定）= ERC 0 fatal/0 error、
#             DRC state=passed 且 totalCount=0 且 failedItems=0；脚本退出码 0 并打印 [PASS]。
# 【成立条件】工程已由用户 GUI 或 AI 生成原理图+PCB；测试1 doctor 通过；
#             不碰用户会话，勿用 origin:user 会话跑本脚本。
# 【失败处理】退出码 1=[FAIL]（业务未清零）；退出码 2=[待核实]（环境/前置不满足，不硬套通过）。
#             顶层 ok:false=JS 执行异常，看 error 字段；failedItems>0=检查不完整（docs/06 K4），
#             不得视为通过，须按 value.notes / boards 明细排查。
# 【出处】API 由 2026-12-14 `lceda-pro doc api --class-name` 现场实证：SCH_Drc.check /
#         PCB_Drc.check / PCB_Drc.getDrcResult / IPCB_DrcResult / DMT_EditorControl；
#         判读口径见指南§8.1（ok:true 仅代表代码跑完）+ docs/09 ERC=0 判定表 + docs/06 K4。
# ============================================================================
set -u
SESSION="${1:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
JS="$HERE/erc_drc_check.js"

if ! command -v lceda-pro >/dev/null 2>&1; then
  echo "[待核实] lceda-pro 不在 PATH，请先安装嘉立创EDA专业版 V4.1.93+ 并配置 CLI。"; exit 2
fi
if [ -z "$SESSION" ] || [ "$SESSION" = "<sessionId>" ]; then
  echo "[待核实] 未提供 sessionId。用法：bash tests/test_02_erc_drc_clean.sh <sessionId>"; exit 2
fi
if [ ! -f "$JS" ]; then echo "[待核实] 缺少配套 $JS"; exit 2; fi

echo "--- invoke: $JS (session=$SESSION) ---"
RAW="$(lceda-pro invoke --session "$SESSION" --code-file "$JS" --timeout 120000 2>&1)"
echo "$RAW"
# 剥离噪声后取 JSON 行，用 python 解析（避免 grep 正则误判嵌套 JSON）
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
# 业务结论在 value.ok（顶层 ok 只代表 JS 跑完）
if echo "$BUSINESS_OK" | grep -q 'BIZ_OK'; then
  echo "[PASS] ERC=0（0 fatal/0 error）且 DRC passed（0 违规、结果完整）。"
elif echo "$BUSINESS_OK" | grep -q 'BIZ_FAIL'; then
  echo "[FAIL] 业务判定 value.ok=false，ERC/DRC 未清零，见 value.erc / value.drc / value.notes 明细。"; exit 1
else
  echo "[待核实] 无法解析输出，人工核对上方 JSON（不硬套通过）。"; exit 2
fi
