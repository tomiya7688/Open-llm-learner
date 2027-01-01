# {"責務":"計算の関数の一覧（utility_index.json）を作り直す","処理":["core/cmd/mods/train の対象モジュールを ast で解析する","一覧を書き出す"],"引数":{},"戻り値":"終了コード 0","エラー":"書き込めない時は例外を出す"}
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "core", "cmd", "mods", "train")
sys.path.insert(0, os.path.abspath(ROOT))
import utility_dispatch  # noqa: E402

if __name__ == "__main__":
    base = os.path.abspath(ROOT)
    n = utility_dispatch.build_index(base, os.path.join(base, "utility_index.json"))
    print(f"一覧を作り直しました: {n} 件")
