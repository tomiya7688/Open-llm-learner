#!/usr/bin/env bash
# 作業表・設計書・人物像・リンクの検査を、この順に一括で実行し、一行ずつ PASS か FAIL を出す（クラウド用・外部通信なし）。
# {"責務":{"main":"四つの検査を順に実行し、それぞれの結果を PASS・FAIL の一行で出す。一つでも FAIL なら非ゼロで終わる"},
#  "処理":["作業表の検査（check_backlog.py）を実行する","設計書の検査（check_docs.py docs）を実行する","人物像の検査（check_persona_gaps.py）を実行する","変更した設計書（git の未コミット・未追跡の docs/design/*.md）のリンクを検査する","検査ごとに PASS・FAIL を一行で出し、最後に件数を出す"],
#  "引数":{"引数":"省略可。指定があれば、リンク検査の対象をそのファイルにする（docs/design の相対パスまたは絶対パス）"},
#  "戻り値":"終了コード（0 は全件 PASS、1 は一件でも FAIL）",
#  "副作用":{"ファイル":"なし（読取りのみ）","外部":"なし"}}
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT" || exit 1

PASS_COUNT=0
FAIL_COUNT=0

# 検査を一つ実行し、終了コードで PASS・FAIL を一行出す
# 引数: 検査の名前、続けて実行するコマンド
run_check() {
  local name="$1"
  shift
  if "$@" >/tmp/run_all_checks_"$$".log 2>&1; then
    echo "PASS $name"
    PASS_COUNT=$((PASS_COUNT + 1))
  else
    echo "FAIL $name（終了コード $?）"
    FAIL_COUNT=$((FAIL_COUNT + 1))
  fi
  rm -f /tmp/run_all_checks_"$$".log
}

# リンク検査の対象を決める。引数があればそれを使い、無ければ未コミット・未追跡の設計書を使う
# 引数: 省略可（対象のファイル）
link_targets() {
  if [ "$#" -gt 0 ]; then
    printf '%s\n' "$@"
    return
  fi
  git status --porcelain -- docs/design 2>/dev/null | awk '{print $NF}' | grep '\.md$' || true
}

mapfile -t LINK_FILES < <(link_targets "$@")

run_check "作業表（check_backlog.py）" python3 tools/cloud/check_backlog.py
run_check "設計書（check_docs.py docs）" python3 tools/check_docs.py docs
run_check "人物像（check_persona_gaps.py）" python3 tools/cloud/check_persona_gaps.py
if [ "${#LINK_FILES[@]}" -eq 0 ]; then
  echo "PASS リンク（変更した設計書は無し）"
  PASS_COUNT=$((PASS_COUNT + 1))
else
  run_check "リンク（変更した設計書 ${#LINK_FILES[@]} 件）" python3 tools/check_links.py "${LINK_FILES[@]}"
fi

echo "合計: PASS ${PASS_COUNT} 件、FAIL ${FAIL_COUNT} 件"
[ "$FAIL_COUNT" -eq 0 ]
