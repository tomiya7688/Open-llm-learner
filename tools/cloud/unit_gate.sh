#!/usr/bin/env bash
# 作業単位の量のゲート。実測の変更量が目安の 80% に届くまで「報告してよい」とは出さない。
# 使い方: tools/cloud/unit_gate.sh [base（既定 origin/main）] [目安（既定 5000）]
# 終了コード: 0 = 報告してよい / 2 = まだ足りない（次の候補を同じ単位で進める） / 3 = 候補の合計が足りない（候補を追加する）
set -uo pipefail

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
# 基点: unit_start.sh が記録した単位の基点があれば、それを使う（無ければ引数か origin/main）
STATE=$(git rev-parse --git-dir)/unit
if [ -f "$STATE/base" ]; then BASE_DEFAULT=$(cat "$STATE/base"); else BASE_DEFAULT=origin/main; fi
BASE=${1:-$BASE_DEFAULT}
TARGET=${2:-5000}

# 実測（生成物などは数えない。unit_size.sh と同じ数え方）
MEASURED=$(tools/cloud/unit_size.sh "$BASE" "$TARGET" 2>/dev/null | awk -F'合計: ' '/合計/ { split($2, a, " "); print a[1] }')
MEASURED=${MEASURED:-0}
# 判定の証跡: 基点（単位の基点・既定 origin/main）ごとに .git/unit/evidence へ一行ずつ残す
BASE_SHA=$(git rev-parse --short "$BASE" 2>/dev/null || echo unknown)
EVIDENCE_DIR="$STATE/evidence"
record() {
  # {"責務":{"record":"判定を一行の証跡として追記する"},"処理":["時刻・HEAD・基点・実測・判定を TSV に足す"],"引数":{"$1":"判定の文言"}}
  mkdir -p "$EVIDENCE_DIR"
  # 候補の合計と残りの必要量も残す（次の見積もりの参考にするため）
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$(git rev-parse --short HEAD)" "$BASE_SHA" \
    "${MEASURED}" "${BACKLOG_TOTAL:-0}" "$((TARGET - MEASURED))" "$1" >> "$EVIDENCE_DIR/gate-$BASE_SHA.tsv"
}
MIN=$((TARGET * 80 / 100))
echo "実測: ${MEASURED} 行 / 下限: ${MIN} 行 / 目安: ${TARGET} 行"

# 候補の残りの合計（候補が尽きていれば、次の単位を組めない）
BACKLOG_TOTAL=$(python3 tools/cloud/pick_units.py "$(dirname "$0")/../../.claude/cloud-rules/UNIT_BACKLOG.tsv" "$TARGET" 2>/dev/null | awk -F'合計見積もり: ' '/合計見積もり/ { split($2, a, " "); print a[1] }')
echo "候補の見積もり合計: ${BACKLOG_TOTAL:-0} 行"

if [ "${MEASURED}" -ge "$MIN" ]; then
  echo "判定: 報告してよい（量が下限を超えました）"
  record "報告してよい"
  exit 0
fi
# 足りない分（目安 − 実測）を候補で埋められるかを見る（完了した候補は減るので、残りの分だけを求める）
NEED=$((TARGET - MEASURED))
if [ "${BACKLOG_TOTAL:-0}" -lt "$NEED" ]; then
  echo "判定: 候補が足りません（残り ${NEED} 行に対して候補が ${BACKLOG_TOTAL:-0} 行）。UNIT_BACKLOG.tsv に既存部分の改良や試験の拡充を追加してから続けてください。"
  record "候補が足りない"
  exit 3
fi
echo "判定: まだ足りません。次の候補を同じ単位に入れて続けてください（報告はしない）。"
python3 tools/cloud/pick_units.py "$(dirname "$0")/../../.claude/cloud-rules/UNIT_BACKLOG.tsv" "$TARGET" 2>/dev/null | head -n 5
record "まだ足りない"
exit 2
