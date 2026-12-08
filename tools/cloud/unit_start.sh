#!/usr/bin/env bash
# 「次」の開始時に作業単位を始める。単位の基点（今の HEAD）を記録し、停止フックを有効にする。
# 記録は作業ツリーの外（.git の中）に置くので、コミットされない。
# 使い方: tools/cloud/unit_start.sh
set -euo pipefail
ROOT=$(git rev-parse --show-toplevel)
STATE=$(git rev-parse --git-dir)/unit
mkdir -p "$STATE"
git -C "$ROOT" rev-parse HEAD > "$STATE/base"
echo 0 > "$STATE/loops"
touch "$STATE/active"
echo "単位を開始: 基点 $(cut -c1-8 "$STATE/base")。量のゲート（unit_gate.sh）が exit 0 になるまで続けます。"
