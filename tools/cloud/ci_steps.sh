#!/usr/bin/env bash
# .github/workflows/ci.yml の check ジョブと同じ手順を、ローカルで順に実行する（PR を作る前のゲートから呼ぶ）。
# ci.yml の手順を変えたら、このファイルも同じに直すこと。
set -euo pipefail
ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"

echo "== UTF-8 と JSON の検査"
python3 - <<'PY'
import json
import sys
from pathlib import Path

failures = []
checked = 0
for path in Path(".").rglob("*"):
    if not path.is_file() or any(part in {".git", "node_modules", ".venv"} for part in path.parts):
        continue
    if path.suffix.lower() not in {".md", ".json"}:
        continue
    try:
        content = path.read_text(encoding="utf-8-sig")
        if "\x00" in content:
            raise ValueError("contains a NUL byte")
        if path.suffix.lower() == ".json":
            json.loads(content)
        checked += 1
    except (UnicodeError, ValueError) as exc:
        failures.append(f"{path}: {exc}")

print(f"Validated {checked} Markdown/JSON files")
if failures:
    print("\n".join(failures), file=sys.stderr)
    sys.exit(1)
PY

echo "== 設計書の試験名の検査"
python3 tools/cloud/check_design_tests.py
echo "== 作業候補表の検査"
python3 tools/cloud/check_backlog.py

echo "== 文書とリンクの検査"
python3 tools/check_docs.py
find docs -name '*.md' -print0 | xargs -0 python3 tools/check_links.py tools/strata_adapter/README.md

echo "== プリセットの検査"
python3 -m pip install --quiet jsonschema
python3 tools/validate_presets.py
python3 -m unittest discover -s tools -p "test_validate_presets.py"

echo "== strata_adapter の試験"
python3 -m unittest discover -s tools/strata_adapter

echo "== Go の試験"
(
  cd core
  gofmt -l . | tee /dev/stderr | (! grep .)
  go vet ./...
  go test -race -timeout 60m ./...
)
echo "== 全ての検査が通りました"
