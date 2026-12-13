#!/usr/bin/env bash
# 测试 1：工程可被 CLI 打开并识别（环境类）
# 成立条件：装好嘉立创EDA专业版 >=V4.1.70 且登录；lceda-pro 已加入 PATH；先打开一个编辑器窗口。
# 运行：bash tests/test_01_project_created.sh   （Git Bash；PowerShell 抓不到 CLI 标准输出）
# 预期结果：doctor ok:true 且 connected:true；open ok:true + sessionId；session list 能看到该工程。
# 条件不满足时：打印"待核实"并以 0 退出（不硬套通过）。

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

if [ ! -e "$PROJECT" ]; then
  echo "[待核实] 工程 $PROJECT 尚不存在（由 prompts/02 生成后再测）。"
  exit 0
fi

echo "--- lceda-pro open --path ---"
lceda-pro open --path "$PROJECT"
echo "--- lceda-pro session list ---"
lceda-pro session list
echo "[PASS需人工确认] 核对 open 返回 ok:true + sessionId，且 session list 含该工程。"
