#!/usr/bin/env bash
# 作業単位の今の状態と、量のゲートの判定の履歴を表示する（読むだけで、何も変えない）。
# 表示: 有効かどうか・基点・ループ数、判定の履歴（基点ごとの直近の行）、評価の証跡があればその場所。
# 使い方: tools/cloud/unit_status.sh [表示する判定の行数（既定 5）]
set -uo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
STATE=$(git rev-parse --git-dir)/unit
LINES=${1:-5}

if [ -f "$STATE/active" ]; then echo "状態: 有効（単位を進めています）"; else echo "状態: 無効（単位は始まっていません）"; fi
if [ -f "$STATE/base" ]; then echo "基点: $(cut -c1-8 "$STATE/base")"; else echo "基点: 記録なし"; fi
echo "ループ数: $(cat "$STATE/loops" 2>/dev/null || echo 0)"

echo "--- 量のゲートの判定（直近 $LINES 行）"
echo "時刻(UTC)	HEAD	基点	実測	候補の合計	残りの必要量	判定"
if ls "$STATE"/evidence/gate-*.tsv >/dev/null 2>&1; then
  tail -q -n "$LINES" "$STATE"/evidence/gate-*.tsv | tail -n "$LINES"
else
  echo "（判定の履歴はまだありません）"
fi

echo "--- 評価の履歴（基点ごとの直近の行: 時刻・HEAD・基点・失敗の数・証跡）"
if ls "$STATE"/evidence/eval-*.tsv >/dev/null 2>&1; then
  tail -q -n 1 "$STATE"/evidence/eval-*.tsv
else
  echo "（評価の履歴はまだありません）"
fi
