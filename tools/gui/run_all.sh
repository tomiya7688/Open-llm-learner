#!/usr/bin/env bash
# Node 試験と Python 試験を一括で実行し、件数と失敗の件数を出す。
# Node: tools/gui 直下の *.test.js と test_*.js を `node --test` で 1 つずつ回す。
# Python: tools/gui 直下の test_*.py と core/cmd/mods/train 直下の test_*.py を `python3 -m unittest` で 1 つずつ回す。
# 使い方: bash tools/gui/run_all.sh
# 環境変数: PER_FILE_TIMEOUT（Node の 1 ファイル上限秒、既定 240）、PY_PER_FILE_TIMEOUT（Python の 1 ファイル上限秒、既定 120）。
# 一つずつ順に動かすのは、Playwright の Chromium を同時に多く起動しないため。
# 終了コード: 失敗が一つも無ければ 0、一つでもあれば 1（ファイルがタイムアウトした時も失敗に数える）。
set -uo pipefail

# このスクリプトの場所（tools/gui）を基準にし、どこから呼んでも同じ結果にする。
GUI_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$GUI_DIR/../.." && pwd)
cd "$GUI_DIR" || exit 1

# Python 試験を置くフォルダ（tools/gui と core/cmd/mods/train）。各試験は自分のフォルダを作業場所にして動かす。
PY_DIRS=("$GUI_DIR" "$REPO_ROOT/core/cmd/mods/train")

# 1 ファイルあたりの上限秒数。超えた試験は止めて失敗として数える。
PER_FILE_TIMEOUT=${PER_FILE_TIMEOUT:-240}
PY_PER_FILE_TIMEOUT=${PY_PER_FILE_TIMEOUT:-120}
LOG_DIR=$(mktemp -d "${TMPDIR:-/tmp}/gui_run_all.XXXXXX") || exit 1

# Python の実行で .pyc を書き散らさないようにする（リポジトリを汚さない）。
export PYTHONDONTWRITEBYTECODE=1

# 試験ファイルを集める（node_modules の中は見ない）。
mapfile -t FILES < <(find "$GUI_DIR" -maxdepth 1 -type f \( -name '*.test.js' -o -name 'test_*.js' \) | sort)

total_files=${#FILES[@]}
failed_files=0
failed_tests=0
passed_tests=0
failed_list=()

echo "== tools/gui の Node 試験: ${total_files} ファイル"

for file in "${FILES[@]}"; do
  name=$(basename "$file")
  log="$LOG_DIR/$name.log"
  # 上限を超えたら timeout が止める。終了コードは 124 になる。
  timeout "$PER_FILE_TIMEOUT" node --test "$file" >"$log" 2>&1
  code=$?

  # TAP 形式の集計行から件数を読む（無い時は 0 とする）。
  f=$(grep -E '^# fail ' "$log" | tail -n 1 | awk '{print $3}')
  p=$(grep -E '^# pass ' "$log" | tail -n 1 | awk '{print $3}')
  f=${f:-0}
  p=${p:-0}
  passed_tests=$((passed_tests + p))

  if [ "$code" -ne 0 ]; then
    failed_files=$((failed_files + 1))
    # 件数が読めない失敗（タイムアウトや起動失敗）は、少なくとも 1 件として数える。
    if [ "$f" -eq 0 ]; then f=1; fi
    failed_tests=$((failed_tests + f))
    failed_list+=("$name (終了コード $code)")
    echo "  NG  $name  失敗 ${f} 件"
  else
    echo "  ok  $name  成功 ${p} 件"
  fi
done

# Python の試験を集める（各フォルダの直下の test_*.py のみ）。
PY_FILES=()
for dir in "${PY_DIRS[@]}"; do
  # フォルダが無い時は読み飛ばす（別の作業ツリーで呼ばれた時のため）。
  [ -d "$dir" ] || continue
  while IFS= read -r path; do
    PY_FILES+=("$path")
  done < <(find "$dir" -maxdepth 1 -type f -name 'test_*.py' | sort)
done

py_total_files=${#PY_FILES[@]}
py_failed_files=0
py_failed_tests=0
py_passed_tests=0
py_skipped_tests=0
py_failed_list=()

echo "== Python 試験（unittest）: ${py_total_files} ファイル"

for path in "${PY_FILES[@]}"; do
  dir=$(dirname "$path")
  name=$(basename "$path")
  module=${name%.py}
  log="$LOG_DIR/py_$name.log"
  # 試験フォルダを作業場所にして動かす（import が同じフォルダの部品を見つけるため）。サブシェルなので本体の場所は変わらない。
  (cd "$dir" && timeout "$PY_PER_FILE_TIMEOUT" python3 -m unittest "$module") >"$log" 2>&1
  code=$?

  # unittest の出力から件数を読む（Ran N tests と、最後の OK または FAILED 行）。
  ran=$(sed -n 's/^Ran \([0-9]*\) test.*/\1/p' "$log" | tail -n 1)
  ran=${ran:-0}
  summary=$(grep -E '^(OK|FAILED)' "$log" | tail -n 1)
  nf=$(printf '%s\n' "$summary" | sed -n 's/.*failures=\([0-9]*\).*/\1/p')
  ne=$(printf '%s\n' "$summary" | sed -n 's/.*errors=\([0-9]*\).*/\1/p')
  ns=$(printf '%s\n' "$summary" | sed -n 's/.*skipped=\([0-9]*\).*/\1/p')
  nf=${nf:-0}
  ne=${ne:-0}
  ns=${ns:-0}
  fails=$((nf + ne))
  skips=$ns
  passes=$((ran - fails - skips))

  if [ "$code" -ne 0 ]; then
    py_failed_files=$((py_failed_files + 1))
    # 件数が読めない失敗（タイムアウトや読み込みの失敗）は、少なくとも 1 件として数える。
    if [ "$fails" -eq 0 ]; then fails=1; fi
    py_failed_list+=("$name (終了コード $code)")
    echo "  NG  $name  失敗 ${fails} 件（全 ${ran} 件）"
  else
    echo "  ok  $name  成功 ${passes} 件（全 ${ran} 件）"
  fi
  py_failed_tests=$((py_failed_tests + fails))
  py_passed_tests=$((py_passed_tests + passes))
  py_skipped_tests=$((py_skipped_tests + skips))
done

echo
echo "== 結果"
echo "Node 試験ファイル: ${total_files}（失敗したファイル: ${failed_files}）"
echo "Node の成功: ${passed_tests} 件 / 失敗: ${failed_tests} 件"
echo "Python 試験ファイル: ${py_total_files}（失敗したファイル: ${py_failed_files}）"
echo "Python の成功: ${py_passed_tests} 件 / 失敗: ${py_failed_tests} 件 / 飛ばし: ${py_skipped_tests} 件"
echo "合計: 成功 $((passed_tests + py_passed_tests)) 件 / 失敗 $((failed_tests + py_failed_tests)) 件"

if [ "${#failed_list[@]}" -gt 0 ] || [ "${#py_failed_list[@]}" -gt 0 ]; then
  echo "失敗したファイル:"
  for item in "${failed_list[@]}" "${py_failed_list[@]}"; do
    echo "  - $item"
  done
  echo "詳細ログ: $LOG_DIR"
  exit 1
fi

# 成功時はログを残さない。
rm -rf "$LOG_DIR"
exit 0
