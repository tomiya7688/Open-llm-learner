#!/usr/bin/env bash
# 「次」の開始時に作業単位を始める。単位の基点（今の HEAD）を記録し、停止フックを有効にする。
# 記録は作業ツリーの外（.git の中）に置くので、コミットされない。
# 使い方: tools/cloud/unit_start.sh [--force]（前の単位が 4000 行未満の時は拒否し、基点を動かさない）
set -euo pipefail
ROOT=$(git rev-parse --show-toplevel)
STATE=$(git rev-parse --git-dir)/unit
mkdir -p "$STATE"
# 前の単位の基点が残っていて、まだゲートを通っていなければ、基点を動かさずに拒否する（--force で明示的に開始）
if [ -f "$STATE/base" ] && [ "${1:-}" != "--force" ]; then
  OLD_BASE=$(cat "$STATE/base")
  OLD_MEASURED=$(tools/cloud/unit_size.sh "$OLD_BASE" 5000 2>/dev/null | awk -F'合計: ' '/合計/ { split($2, a, " "); print a[1] }' || true)
  OLD_MEASURED=${OLD_MEASURED:-0}
  if [ "$OLD_MEASURED" -lt 4000 ]; then
    echo "拒否: 前の単位がまだ量のゲートを通っていません（実測 ${OLD_MEASURED} 行 / 下限 4000 行）。基点は動かしません。同じ単位を続けてください。" >&2
    echo "どうしても新しい単位にする場合だけ --force を付けてください。" >&2
    exit 4
  fi
fi
git -C "$ROOT" rev-parse HEAD > "$STATE/base"
echo 0 > "$STATE/loops"
touch "$STATE/active"
echo "単位を開始: 基点 $(cut -c1-8 "$STATE/base")。量のゲート（unit_gate.sh）が exit 0 になるまで続けます。"
