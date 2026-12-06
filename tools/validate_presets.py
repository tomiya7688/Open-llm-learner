#!/usr/bin/env python3
"""プリセットJSONを、対応するJSON Schemaで検査する。

使い方:
  python3 tools/validate_presets.py            # presets/ 配下をすべて検査
  python3 tools/validate_presets.py <file...>  # 指定したファイルだけ検査

検査の対応:
  *.model-preset.json -> schemas/model-preset.schema.json
  *.agent-preset.json -> schemas/agent-preset.schema.json
  それ以外のJSONは対象外（一覧には出さない）。
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / "schemas"
PRESET_DIR = ROOT / "presets"

# 接尾辞から、使うスキーマのファイル名を決める。
SUFFIX_TO_SCHEMA = {
    ".model-preset.json": "model-preset.schema.json",
    ".agent-preset.json": "agent-preset.schema.json",
}


def schema_for(path):
    """
    責務: ファイル名の接尾辞から、検査に使うスキーマのパスを返す。
    引数: path（検査するJSONのパス）
    戻り値: スキーマのパス。対応がなければ None。
    """
    name = path.name
    for suffix, schema_name in SUFFIX_TO_SCHEMA.items():
        if name.endswith(suffix):
            return SCHEMA_DIR / schema_name
    return None


def validate_file(path, validator_cls):
    """
    責務: 1つのプリセットを、対応するスキーマで検査する。
    処理: JSONを読み、スキーマの全エラーを集める。
    引数: path（検査するJSON）、validator_cls（jsonschemaのバリデータ）
    戻り値: エラーの説明の一覧。空なら問題なし。
    副作用: なし（読み取りのみ）。
    エラー: JSONとして読めない場合は、その内容をエラーの一覧に入れる。
    補足: 対応するスキーマがないファイルは、呼び出し側で除外する。
    """
    schema_path = schema_for(path)
    try:
        instance = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return [f"JSONとして読めません: {exc}"]
    schema = json.loads(schema_path.read_text(encoding="utf-8-sig"))
    validator = validator_cls(schema)
    errors = []
    for err in sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path)):
        location = "/".join(str(p) for p in err.absolute_path) or "(ルート)"
        errors.append(f"{location}: {err.message}")
    return errors


def main(argv):
    """
    責務: 指定された（または presets/ 配下の）プリセットをすべて検査し、結果を表示する。
    処理: 対象を集め、1つずつ検査し、問題があれば終了コードを1にする。
    引数: argv（コマンドライン引数の一覧。空なら presets/ 配下すべて）
    戻り値: 終了コード。問題がなければ 0、あれば 1、使い方の誤りは 2。
    副作用: 結果を標準出力と標準エラーに出す。
    エラー: jsonschema が無い場合は、導入方法を表示して 2 を返す。
    補足: 検査対象の数を先に表示し、0件なら失敗として扱う（検査漏れを防ぐため）。
    """
    try:
        from jsonschema import Draft202012Validator as validator_cls
    except ImportError:
        print("jsonschema が必要です: pip install jsonschema", file=sys.stderr)
        return 2

    if argv:
        targets = [Path(a) for a in argv]
    else:
        targets = sorted(p for p in PRESET_DIR.rglob("*.json") if schema_for(p))

    targets = [t for t in targets if schema_for(t)]
    if not targets:
        print("検査対象のプリセットが0件です。", file=sys.stderr)
        return 1

    failed = 0
    for path in targets:
        errors = validate_file(path, validator_cls)
        rel = path.resolve().relative_to(ROOT) if path.resolve().is_relative_to(ROOT) else path
        if errors:
            failed += 1
            print(f"NG  {rel}")
            for e in errors:
                print(f"    - {e}")
        else:
            print(f"OK  {rel}")

    print(f"検査: {len(targets)}件、問題あり: {failed}件")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
