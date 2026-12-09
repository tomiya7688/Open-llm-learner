#!/usr/bin/env bash
# 評価の結果の表を作る。行の TSV（結果・項目・時間・記録）を読み、失敗を先頭に並べた Markdown の表を標準出力に書く。
# 使い方: tools/cloud/render_eval_table.sh <rows.tsv>
# 表の並び: 失敗を先頭、そのあとに通過と参考の行（入れた順のまま）。
set -euo pipefail

ROWS=${1:?使い方: render_eval_table.sh <rows.tsv>}
{
  echo "| 項目 | 結果 | 時間 | 記録 |"
  echo "| --- | --- | --- | --- |"
  awk -F'\t' '$1=="失敗" { printf "| %s | 失敗 | %s秒 | %s |\n", $2, $3, $4 }' "$ROWS"
  awk -F'\t' '$1!="失敗" { printf "| %s | %s | %s%s | %s |\n", $2, $1, $3, ($3=="-" ? "" : "秒"), $4 }' "$ROWS"
}
