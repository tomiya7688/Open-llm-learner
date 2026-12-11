#!/usr/bin/env bash
# 背景待ちの印を付け外しする。使い方: bg_wait.sh start|stop
# {"責務":{"main":"背景作業の完了を待つ間だけ、停止フックが通知を出さないようにする印を管理する"},
#  "処理":["start で印（.git/unit/bg_wait）を作る","stop で印を消す","それ以外の引数は使い方を出して失敗する"],
#  "引数":["start|stop"],"戻り値":["exit 0 成功 / exit 2 使い方の誤り"],
#  "副作用":{"ファイル":"印（.git/unit/bg_wait）の作成・削除"}}
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
dir="$(git -C "$root" rev-parse --git-dir)/unit"
mkdir -p "$dir"
case "${1:-}" in
  start) date -u +%Y-%m-%dT%H:%M:%SZ > "$dir/bg_wait" ;;
  stop) rm -f "$dir/bg_wait" ;;
  *) echo "使い方: bg_wait.sh start|stop" >&2; exit 2 ;;
esac
