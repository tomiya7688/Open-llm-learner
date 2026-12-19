#!/usr/bin/env bash
# tools/gui 配下の Node 試験（*.test.js と test_*.js）を一括で実行し、失敗の件数を出す。
# 使い方: bash tools/gui/run_all.sh
# 各ファイルは `node --test` で 1 つずつ順に動かす（Playwright の Chromium を同時に多く起動しないため）。
# 終了コード: 失敗が一つも無ければ 0、一つでもあれば 1（ファイルがタイムアウトした時も失敗に数える）。
set -uo pipefail

# このスクリプトの場所（tools/gui）を基準にし、どこから呼んでも同じ結果にする。
GUI_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$GUI_DIR" || exit 1

# 1 ファイルあたりの上限秒数。超えた試験は止めて失敗として数える。
PER_FILE_TIMEOUT=${PER_FILE_TIMEOUT:-240}
LOG_DIR=$(mktemp -d "${TMPDIR:-/tmp}/gui_run_all.XXXXXX") || exit 1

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

echo
echo "== 結果"
echo "試験ファイル: ${total_files}（失敗したファイル: ${failed_files}）"
echo "成功した試験: ${passed_tests} 件"
echo "失敗した試験: ${failed_tests} 件"
if [ "${#failed_list[@]}" -gt 0 ]; then
  echo "失敗したファイル:"
  for item in "${failed_list[@]}"; do
    echo "  - $item"
  done
  echo "詳細ログ: $LOG_DIR"
  exit 1
fi

# 成功時はログを残さない。
rm -rf "$LOG_DIR"
exit 0
