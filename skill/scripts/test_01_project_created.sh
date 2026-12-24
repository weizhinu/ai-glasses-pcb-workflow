#!/usr/bin/env bash
# ============================================================================
# 测试 1：工程可被 CLI 打开并识别（环境类）—— 可运行 + 真跑留证
# ----------------------------------------------------------------------------
# 【安装步骤】装嘉立创EDA专业版 >=V4.1.70 且登录；lceda-pro 加入 PATH（本机 D:\lceda-pro\）。
# 【运行命令】bash tests/test_01_project_created.sh   （Git Bash；PowerShell 抓不到 CLI 标准输出）
# 【预期结果】doctor ok:true 且 connected:true；open ok:true + sessionId；session list 能看到该工程。
# 【成立条件】先打开一个编辑器窗口（connected=true 前置）；工程 projects/...eprj3 已生成。
# 【失败处理】条件不满足打印"[待核实]"并以 0 退出（不硬套通过）；doctor ok 非 true 则 [FAIL] 退出 1。
# 【出处】doctor/open/session list 命令见 docs/08 §3.1/§3.3 [T008 实证]；判读口径见指南§8.1。
# ============================================================================

set -u
# 2026-12-20 TASK-111 修复：原硬编码路径指向目录 esp32s3_min_system.eprj3（非 .eprj3 文件），
# [ -s ] 判不过导致 [待核实] exit 0。改为按脚本位置推导仓库根 + 指向真工程文件（绝对路径）。
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(git -C "$HERE" rev-parse --show-toplevel 2>/dev/null || echo "")"
if [ -z "$ROOT" ]; then echo "[FAIL] 无法定位仓库根目录（git rev-parse 失败）。"; exit 1; fi
PROJECT="$ROOT/projects/esp32s3_min_system/esp32s3_min_system.eprj3/ESP32最小系统demo_.eprj3"

if ! command -v lceda-pro >/dev/null 2>&1; then
  echo "[待核实] lceda-pro 不在 PATH，请先安装嘉立创EDA专业版 V4.1.70+ 并配置 CLI。"
  exit 0
fi

echo "--- lceda-pro doctor ---"
DOCTOR="$(lceda-pro doctor 2>&1)"
echo "$DOCTOR"
if ! echo "$DOCTOR" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then
  echo "[FAIL] doctor 顶层 ok 非 true。"
  exit 1
fi
if ! echo "$DOCTOR" | grep -q '"connected"[[:space:]]*:[[:space:]]*true'; then
  echo "[待核实] connected=false，请先打开一个编辑器窗口再重试。"
  exit 0
fi

if [ ! -s "$PROJECT" ]; then
  echo "[待核实] 真工程文件不存在或为 0 字节：$PROJECT"
  exit 2
fi

echo "--- lceda-pro open --path --headless true ---"
OPEN="$(lceda-pro open --path "$PROJECT" --headless true 2>&1)"
echo "$OPEN"
echo "--- lceda-pro session list ---"
lceda-pro session list
# 会话卫生：回收本脚本 open 的 headless 会话，不碰 origin:user 会话
SID="$(echo "$OPEN" | python -c 'import sys,json
for l in sys.stdin:
    s=l.strip()
    if s.startswith("{"):
        try:
            d=json.loads(s)
            if d.get("ok") and d.get("value",{}).get("sessionId"):
                print(d["value"]["sessionId"]); break
        except Exception: pass' 2>/dev/null)"
if [ -n "$SID" ]; then
  echo "--- 回收本会话 $SID ---"
  lceda-pro session close --session "$SID" --destroy 2>&1 | grep -v 'libpng warning\|NODE_OPTION'
fi
# 自动判定（TASK-111）：open 顶层 ok:true + 拿到 sessionId + session list 含该工程 → PASS
OPEN_OK="$(echo "$OPEN" | python -c 'import sys,json
ok=False
for l in sys.stdin:
    s=l.strip()
    if s.startswith("{"):
        try:
            d=json.loads(s)
            ok=bool(d.get("ok") and d.get("value",{}).get("sessionId")); break
        except Exception: pass
print("1" if ok else "0")' 2>/dev/null)"
SEEN="$(lceda-pro session list 2>/dev/null | grep -c "$PROJECT" || true)"
if [ "$OPEN_OK" = "1" ] && [ -n "$SID" ] && [ "$SEEN" -ge 1 ]; then
  echo "[PASS] doctor connected=true；open ok:true + sessionId=$SID；session list 含该工程。"
else
  echo "[FAIL] open/session 校验未通过：OPEN_OK=$OPEN_OK SID=${SID:-<empty>} SEEN=$SEEN。"
  exit 1
fi
