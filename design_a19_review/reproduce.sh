#!/bin/bash
# A19 包复现入口 —— 从本包出发重跑整轮，无需依赖冻结包以外的任何东西。
#
# 用法
# ----
#     cd design_a19_review && bash reproduce.sh
#
# 每一步都打印 PASS/FAIL；任何一步失败即整体退出非 0。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
cd "$HERE" || exit 1

FAILED=0
step() { echo; echo "===== $1 ====="; }
verdict() {  # verdict <名称> <退出码>
  if [ "$2" -eq 0 ]; then echo "  [PASS] $1"; else echo "  [FAIL] $1 (exit=$2)"; FAILED=1; fi
}

step "0. 包清单自校验"
python3 make_manifest_a19.py --check
verdict "包清单自校验" $?

step "1. 构建候选（枚举替换 + 命中数断言 + 字节域证明）"
python3 build_a19.py
verdict "build_a19.py" $?

step "2. 生成判据套件（从冻结的 check_a18.py + 门禁的对比度尺）"
python3 gen_check_a19.py
verdict "gen_check_a19.py" $?

step "3. 三阶段检查（A7_CONTROL / RED_A18 / GREEN_A19）"
RUN=/tmp/roi-a19-run
rm -rf "$RUN"; mkdir -p "$RUN"
cp "$HERE/A7_baseline.html" "$RUN/A7_baseline.html"
cp "$HERE/A18_parent.html" "$RUN/A18.html"
cp "$HERE/A19.html" "$RUN/A19.html"
( cd "$RUN" && python3 "$HERE/check_a19.py" | tail -12 )
verdict "check_a19.py（三阶段 + 五件断言）" ${PIPESTATUS[0]:-1}

step "4. 像素恒等三腿（阈值 0）"
python3 verify_a19_identity.py
verdict "verify_a19_identity.py" $?

step "5. 裁决账本校验（含变异测试）"
python3 check_ledger_a19.py
verdict "check_ledger_a19.py" $?
python3 check_ledger_a19.py --self-test
verdict "check_ledger_a19.py --self-test" $?

step "6. 记录交叉核对（含工件级变异测试）"
python3 check_record_a19.py
verdict "check_record_a19.py" $?
python3 check_record_a19.py --mutation-self-test
verdict "check_record_a19.py --mutation-self-test" $?

step "7. 复桶核对（实测产物 ↔ 账本 ↔ 评审记录）"
# 归档实测产物 adjudication_rebucket_A19.json 由 measure_rebuckets_a19.py 生成
# （K/M/P 同尺；本步只核对归档产物与账本是否互相自洽，不重跑浏览器 ⇒ 清单不漂移）。
python3 check_rebucket_a19.py
verdict "check_rebucket_a19.py" $?
python3 check_rebucket_a19.py --self-test
verdict "check_rebucket_a19.py --self-test" $?

echo
if [ "$FAILED" -eq 0 ]; then echo "===== A19 复现全绿 ====="; else echo "===== 复现存在失败项 ====="; fi
exit $FAILED
