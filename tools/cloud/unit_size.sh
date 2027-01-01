#!/usr/bin/env bash
# 作業単位の変更量を測る。base からの追加・削除の行数を数え、約5000行の目安に届くかを示す。
# 使い方: tools/cloud/unit_size.sh [base（既定 origin/main）] [目安の行数（既定 5000）]
# 生成物・ロックファイル・バイナリは数えない（変更量の水増し防止）。
set -euo pipefail

BASE=${1:-origin/main}
TARGET=${2:-5000}
ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"

# 数えない対象: ロックファイル・生成物・キャッシュ・文書の原本（PDF等）
EXCLUDES=(
  ':(exclude)*.lock'
  ':(exclude)*-lock.json'
  ':(exclude)*.pb.go'
  ':(exclude)*__pycache__*'
  ':(exclude)*.pyc'
  ':(exclude)*utility_index.json'  # 関数の一覧は生成物（tools/cloud/build_utility_index.py）なので量に入れない
  ':(exclude)*.pdf'
  ':(exclude)*.png'
  ':(exclude)*.jpg'
)

# --numstat の出力は「追加 削除 ファイル」。バイナリ（-）は 0 として数える
read -r ADDED DELETED FILES < <(
  git diff --numstat "$BASE"...HEAD -- . "${EXCLUDES[@]}" |
    awk '$1 ~ /^[0-9]+$/ { a += $1; d += $2; n++ } END { printf "%d %d %d\n", a+0, d+0, n+0 }'
)
TOTAL=$((ADDED + DELETED))
PCT=$(( TOTAL * 100 / TARGET ))

echo "基準: $BASE..HEAD"
echo "ファイル数: $FILES / 追加: $ADDED / 削除: $DELETED / 合計: $TOTAL 行"
echo "目安 $TARGET 行に対して: ${PCT}%"
if [ "$TOTAL" -lt "$TARGET" ]; then
  echo "判定: 目安に届いていません。既存の設計の範囲で、試験の拡充・検査の自動化・既存部分の堅牢化などを足してください（水増しはしない）。"
  exit 2
fi
echo "判定: 目安に届きました。"
