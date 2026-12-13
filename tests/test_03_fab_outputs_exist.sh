#!/usr/bin/env bash
# 测试 3：制造文件完整导出（交付类）
# 成立条件：测试2通过；已用 lceda-pro invoke 导出 Gerber/Drill/BOM/STEP 到 exports/。
# 预期结果：exports/ 下 Gerber（各层）、钻孔文件、BOM、STEP 齐全且非空。
# 边界：文件存在 != 可打样，打样前仍按 docs/04 人工核对清单逐项过。
# 导出用 invoke API 须按 `lceda-pro doc api` 查询填写，不凭记忆编造。

set -u
EXPORT_DIR="exports"

echo "--- 检查 $EXPORT_DIR 制造文件 ---"
missing=0
check() {
  local pattern="$1" label="$2"
  if compgen -G "$EXPORT_DIR/$pattern" >/dev/null 2>&1; then
    echo "[OK] $label"
  else
    echo "[MISS] $label (期望匹配: $pattern)"
    missing=1
  fi
}

check '*.gbr'    'Gerber 各层'
check '*.gtl'    'Gerber 顶层(.gtl，备选命名)'
check '*.gbl'    'Gerber 底层(.gbl，备选命名)'
check '*.drl'    '钻孔文件'
check '*BOM*'    'BOM'
check '*.step'   'STEP 3D'
check '*.STEP'   'STEP 3D(大写扩展名)'

if [ "$missing" -eq 0 ]; then
  echo "[PASS] 制造文件齐全（存在性检查）。打样前仍需按 docs/04 人工核对。"
else
  echo "[待核实/FAIL] 制造文件不齐全；先完成导出，并确认实际文件扩展名后调整匹配规则。"
fi
