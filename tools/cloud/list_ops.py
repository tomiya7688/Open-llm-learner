#!/usr/bin/env python3
"""学習操作（LEARN_OPS）の一覧を Markdown で出力する。

core/cmd/mods/train/serve_main.py を ast で読み、LEARN_OPS への代入に出てくる
文字列を出現順に集め、重複を除いて Markdown にする。標準ライブラリのみを使う。
"""

import argparse
import ast
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SRC = REPO_ROOT / "core" / "cmd" / "mods" / "train" / "serve_main.py"
TARGET_NAME = "LEARN_OPS"
TITLE_LINE = "# 学習操作の一覧（自動生成）"
NOTE_LINE = "このファイルは tools/cloud/list_ops.py が作る。手で編集しない。"

# {
#   "責務": "serve_main.py の LEARN_OPS の代入から、登録済みの学習操作名を出現順・重複なしで集める",
#   "処理": "ast で全ノードを走査し、LEARN_OPS を代入する文を行番号順に並べる。各代入の右辺にある文字列定数を位置順に集め、初出だけを残す",
#   "引数": {"source": "serve_main.py の全文（str）"},
#   "戻り値": "学習操作名の list[str]。LEARN_OPS が空のタプルなら空の list",
#   "副作用": "なし",
#   "エラー": "LEARN_OPS への代入が一つも無い時は ValueError。構文エラーは SyntaxError をそのまま送出する",
#   "補足": "代入は素の代入（LEARN_OPS = (...)）と連結（LEARN_OPS = LEARN_OPS + (...)）の両方を対象にする。文字列以外の定数は無視する"
# }
def collect_learn_ops(source: str) -> list[str]:
    tree = ast.parse(source)
    assigns = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(t, ast.Name) and t.id == TARGET_NAME for t in node.targets):
            assigns.append(node)
    if not assigns:
        raise ValueError(f"{TARGET_NAME} への代入が見つからない")
    assigns.sort(key=lambda n: (n.lineno, n.col_offset))

    names: list[str] = []
    seen: set[str] = set()
    for node in assigns:
        consts = [
            sub
            for sub in ast.walk(node.value)
            if isinstance(sub, ast.Constant) and isinstance(sub.value, str)
        ]
        consts.sort(key=lambda c: (c.lineno, c.col_offset))
        for const in consts:
            if const.value not in seen:
                seen.add(const.value)
                names.append(const.value)
    return names

# {
#   "責務": "学習操作名の一覧を Markdown の文字列にする",
#   "処理": "タイトル行、注記、件数の行、箇条書き（- `名前`）の順に並べ、末尾に改行を付ける",
#   "引数": {"names": "学習操作名の list[str]"},
#   "戻り値": "Markdown 全文（str）",
#   "副作用": "なし",
#   "エラー": "なし",
#   "補足": "件数は names の長さ。名前は重複を除いた後の値をそのまま使う"
# }
def render_markdown(names: list[str]) -> str:
    lines = [TITLE_LINE, "", NOTE_LINE, "", f"件数: {len(names)}", ""]
    lines.extend(f"- `{name}`" for name in names)
    return "\n".join(lines) + "\n"

# {
#   "責務": "コマンドライン引数を読み、学習操作の一覧を出力先（ファイルまたは標準出力）へ書く",
#   "処理": "--src で serve_main.py の場所を受け取り（省略時は既定の場所）、collect_learn_ops と render_markdown で Markdown を作る。--out があればその親ディレクトリを作ってファイルに書き、無ければ標準出力へ出す",
#   "引数": {"argv": "コマンドライン引数の list[str]。None の時は sys.argv[1:]"},
#   "戻り値": "終了コード（成功 0、失敗 1）",
#   "副作用": "--out 指定時は出力ファイルを作成・上書きし、親ディレクトリも作る。標準出力への出力、エラー時は標準エラーへの出力",
#   "エラー": "読み込み失敗（OSError）や LEARN_OPS が無い（ValueError）、構文エラー（SyntaxError）は標準エラーに出して 1 を返す",
#   "補足": "例: python3 tools/cloud/list_ops.py --out <path>"
# }
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="LEARN_OPS の一覧を Markdown で出力する")
    parser.add_argument("--out", help="出力先の Markdown ファイル（省略時は標準出力）")
    parser.add_argument("--src", default=str(DEFAULT_SRC), help="読む serve_main.py の場所")
    args = parser.parse_args(argv)

    try:
        source = Path(args.src).read_text(encoding="utf-8")
        names = collect_learn_ops(source)
    except (OSError, ValueError, SyntaxError) as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 1

    text = render_markdown(names)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
