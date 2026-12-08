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

# 1 項目を実行し、表に一行足す。ログは証跡ディレクトリに残し、表には末尾1行だけ書く。
run_item() {
  local name=$1; shift
  local log="$OUT/$(echo "$name" | tr -c 'A-Za-z0-9\n' '_').log"
  if "$@" > "$log" 2>&1; then
    echo "| $name | 通過 | $(tail -n 1 "$log" | tr -d '|') |" >> "$REPORT"
  else
    echo "| $name | 失敗 | $(tail -n 1 "$log" | tr -d '|') |" >> "$REPORT"
    FAILED=1
  fi
}

run_item "文書の検査" python3 tools/check_docs.py docs
run_item "リンクの検査" python3 tools/check_links.py AGENTS.md docs/README.md
run_item "CI と同じ検査" tools/cloud/ci_steps.sh
run_item "学習MODの試験（race）" bash -c 'cd core && go test -race ./cmd/mods/train/'

# 変更量は判定だけを表に書く（届かなくても失敗にはしない。届かない理由は報告で書く）
SIZE=$(tools/cloud/unit_size.sh "$BASE" 2>&1 | tail -n 2 | tr '\n' ' ')
echo "| 変更量（目安 5000 行） | 参考 | ${SIZE//|/} |" >> "$REPORT"

echo "証跡: $REPORT"
cat "$REPORT"
exit $FAILED
