#!/usr/bin/env bash
# レビュー用に、base からの差分を書き出す。レビュー担当へは、このファイルの場所だけを渡す（差分を書き写さない）。
# 使い方: tools/cloud/review_prep.sh <出力ディレクトリ> [base（既定 origin/main）]
set -euo pipefail

OUT=${1:?使い方: review_prep.sh <出力ディレクトリ> [base]}
BASE=${2:-origin/main}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
git diff "$BASE"...HEAD > "$OUT/diff.patch"
git diff --stat "$BASE"...HEAD > "$OUT/stat.txt"
{
  echo "次のファイルだけを読み、差分をレビューしてください。編集はしないでください。"
  echo "差分: $OUT/diff.patch"
  echo "統計: $OUT/stat.txt"
  echo "結論は、重大度付きの箇条書き（指摘なしならその旨）で返してください。"
} > "$OUT/instructions.txt"
echo "差分の行数: $(wc -l < "$OUT/diff.patch")"
echo "指示ファイル: $OUT/instructions.txt"
