#!/usr/bin/env bash
# 作業単位の評価を一度に行う。文書の検査・CI と同じ検査・変更量・学習MODの試験を順に実行し、結果を表にまとめる。
# 使い方: tools/cloud/unit_eval.sh [base（既定 origin/main）] [証跡の出力先（既定 作業ツリー外の一時ディレクトリ）]
# 失敗した項目があれば、最後に非ゼロで終わる。成功扱いにしない（未実行の項目は「未実行」と書く）。
set -uo pipefail

BASE=${1:-origin/main}
ROOT=$(git rev-parse --show-toplevel)
OUT=${2:-$(mktemp -d "${TMPDIR:-/tmp}/unit-eval.XXXXXX")}
mkdir -p "$OUT"
cd "$ROOT"

FAILED=0
REPORT="$OUT/unit_eval.md"
{
  echo "| 項目 | 結果 | 記録 |"
  echo "| --- | --- | --- |"
} > "$REPORT"

# ログの最後の意味のある行を取る（括弧だけの行は飛ばし、表を崩す「|」は除く）
last_note() {
  grep -av '^[][{}[:space:]]*$' "$1" | tail -n 1 | tr -d '|' | tr -s ' '
}

# 1 項目を実行し、表に一行足す。ログは証跡ディレクトリに残し、表には末尾1行だけ書く。
run_item() {
  local name=$1; shift
  local log="$OUT/$(echo "$name" | tr -c 'A-Za-z0-9\n' '_').log"
  if "$@" > "$log" 2>&1; then
    echo "| $name | 通過 | $(last_note "$log") |" >> "$REPORT"
  else
    echo "| $name | 失敗 | $(last_note "$log") |" >> "$REPORT"
    FAILED=1
  fi
}

run_item "文書の検査" python3 tools/check_docs.py docs
run_item "リンクの検査" python3 tools/check_links.py AGENTS.md docs/README.md
run_item "CI と同じ検査" tools/cloud/ci_steps.sh
run_item "学習MODの試験（race）" bash -c 'cd core && go test -race -count=1 ./cmd/mods/train/'
run_item "停止フックの試験" python3 tools/cloud/test_unit_stop.py
run_item "候補表の試験" python3 tools/cloud/test_pick_units.py

# 変更量は判定だけを表に書く（届かなくても失敗にはしない。届かない理由は報告で書く）
SIZE=$(tools/cloud/unit_size.sh "$BASE" 2>&1 | tail -n 2 | tr '\n' ' ')
echo "| 変更量（目安 5000 行） | 参考 | ${SIZE//|/} |" >> "$REPORT"

echo "証跡: $REPORT"
cat "$REPORT"
exit $FAILED
