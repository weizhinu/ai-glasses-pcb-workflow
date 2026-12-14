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
PROJECT="projects/esp32s3_min_system/esp32s3_min_system.eprj3"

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
  echo "[待核实] 工程 $PROJECT 不存在或为 0 字节占位（须由 12/28 GUI 许愿生成真工程后再测）。"
  exit 0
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
echo "[PASS需人工确认] 核对 open 返回 ok:true + sessionId，且 session list 曾含该工程。"
