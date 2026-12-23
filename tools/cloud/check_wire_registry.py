#!/usr/bin/env python3
# wire モジュールの整合を検査する。core/cmd/mods/train/wire_*_check.py の OP_NAME を ast で読み、重複・取り込み漏れ・LEARN_OPS 漏れを一行ずつ表示する。
# {"責務":{"main":"wire 検査の問題を一行ずつ表示し、問題が無ければ「問題なし」と表示する。終了コードは問題の有無を表す"},
#  "処理":["wire_*_check.py を列挙する","ast で OP_NAME の文字列リテラルを読む（import しない）","OP_NAME の重複を調べる","assist_ops*.py の本文に import wire_<名前> が無い wire を調べる","serve_main.py の本文に引用符付きの op 名が無い op を調べる"],
#  "引数":{"--root":"リポジトリのルート（省略時はこのスクリプトの位置から求める）"},
#  "戻り値":{"型":"int","内容":"0 は問題なし、1 は問題あり"},
#  "副作用":{"ファイル":"読むだけ","通信":"なし"},
#  "エラー":{"問題の表示":"構文エラーや OP_NAME の欠落は例外にせず、問題の行として表示する"},
#  "補足":"wire ファイルは import せず、テキストとして読む。検査対象の wire が無い場合は問題なしとみなす。"}

import argparse
import ast
import pathlib
import re
import sys

# wire ファイルの探し方（train フォルダの直下）
WIRE_GLOB = "wire_*_check.py"
# 取り込み元のファイルの探し方
ASSIST_GLOB = "assist_ops*.py"
# LEARN_OPS を持つファイル名
SERVE_MAIN = "serve_main.py"
# リポジトリのルートから train フォルダまでの相対パス
TRAIN_REL = pathlib.Path("core") / "cmd" / "mods" / "train"


# {"責務":"既定のリポジトリのルートを、このスクリプトの位置から求める","処理":["__file__ を解決する","tools/cloud/ の二つ上の階層を返す"],"戻り値":{"型":"pathlib.Path","内容":"リポジトリのルート"},"副作用":{"ファイル":"なし","通信":"なし"}}
def default_root():
    # tools/cloud/check_wire_registry.py から見て二つ上がリポジトリのルート
    return pathlib.Path(__file__).resolve().parents[2]


# {"責務":"wire ファイルの OP_NAME を ast で読み、文字列リテラルなら値を返す","処理":["ast.parse で構文木を作る（構文エラーは問題として返す）","モジュール直下の代入（通常の代入と注釈付き代入）を順に見る","OP_NAME への代入の値が str の定数なら、その値を返す","代入が文字列リテラルでなければ、その問題を返す","OP_NAME への代入が無ければ、その問題を返す"],"引数":{"path":"wire ファイルのパス"},"戻り値":{"型":"tuple","内容":"(OP_NAME の値 または None, 問題の文 または None)"},"副作用":{"ファイル":"読むだけ","通信":"なし"},"エラー":{"構文エラー":"例外にせず、問題の文として返す"},"補足":"モジュールは import しない。値の評価もしない。"}
def read_op_name(path):
    # 文字列として読み、構文木を作る（実行はしない）
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except SyntaxError as exc:
        return None, f"{path.name}: 構文エラー ({exc.msg})"

    # モジュール直下の代入を順に見る（関数の中の代入は対象外）
    for node in tree.body:
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        names = [t.id for t in targets if isinstance(t, ast.Name)]
        if "OP_NAME" not in names:
            continue
        # 文字列リテラルだけを正とする（連結や変数は不可）
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            return value.value, None
        return None, f"{path.name}: OP_NAME が文字列リテラルではありません"

    # 代入が一度も見つからなかった場合
    return None, f"{path.name}: OP_NAME がありません"


# {"責務":"train フォルダの wire ファイルを列挙して、OP_NAME の一覧と問題を集める","処理":["wire_*_check.py を名前順に並べる","各ファイルの OP_NAME を読む","読めたものは (ファイル名, OP_NAME) として集める","読めなかったものは問題の文として集める"],"引数":{"train":"core/cmd/mods/train のパス"},"戻り値":{"型":"tuple","内容":"([(ファイル名, OP_NAME)], [問題の文])"},"副作用":{"ファイル":"読むだけ","通信":"なし"}}
def collect_ops(train):
    ops, problems = [], []
    for path in sorted(train.glob(WIRE_GLOB)):
        op, problem = read_op_name(path)
        if problem is not None:
            problems.append(problem)
        else:
            ops.append((path.name, op))
    return ops, problems


# {"責務":"同じ OP_NAME を持つ wire が複数あるものを問題として返す","処理":["OP_NAME ごとにファイル名を集める","二つ以上のファイルがある OP_NAME を問題の文にする"],"引数":{"ops":"(ファイル名, OP_NAME) の一覧"},"戻り値":{"型":"list","内容":"重複の問題の文の一覧（無ければ空）"},"副作用":{"ファイル":"なし","通信":"なし"}}
def find_duplicates(ops):
    by_op = {}
    for name, op in ops:
        by_op.setdefault(op, []).append(name)
    return [
        f"重複 OP_NAME: {op}: {', '.join(names)}"
        for op, names in sorted(by_op.items())
        if len(names) > 1
    ]


# {"責務":"assist_ops*.py の本文に import されていない wire を問題として返す","処理":["assist_ops*.py の本文を一つにまとめる","各 wire のモジュール名（拡張子を除いた名前）を取る","「import <モジュール名>」が単語として現れるかを調べる","現れない wire を問題の文にする"],"引数":{"train":"core/cmd/mods/train のパス","wire_names":"wire ファイル名の一覧"},"戻り値":{"型":"list","内容":"未取り込みの問題の文の一覧（無ければ空）"},"副作用":{"ファイル":"読むだけ","通信":"なし"},"補足":"単語の境界を見るので、wire_a_check が wire_a_check_x の一部として数えられることは無い。"}
def find_unimported(train, wire_names):
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(train.glob(ASSIST_GLOB)))
    problems = []
    for name in wire_names:
        module = pathlib.Path(name).stem
        if not re.search(r"import " + re.escape(module) + r"\b", text):
            problems.append(f"未取り込み: {name} は assist_ops*.py から import されていません")
    return problems


# {"責務":"serve_main.py の本文に引用符付きで現れない OP_NAME を、LEARN_OPS 漏れの問題として返す","処理":["各 OP_NAME について、二重引用符または単引用符で囲んだ形を探す","どちらの形も無ければ問題の文にする"],"引数":{"ops":"(ファイル名, OP_NAME) の一覧","serve_text":"serve_main.py の本文"},"戻り値":{"型":"list","内容":"LEARN_OPS 漏れの問題の文の一覧（無ければ空）"},"副作用":{"ファイル":"なし","通信":"なし"}}
def find_missing_learn_ops(ops, serve_text):
    problems = []
    for name, op in ops:
        if f'"{op}"' not in serve_text and f"'{op}'" not in serve_text:
            problems.append(f"LEARN_OPS 漏れ: {op} ({name}) は serve_main.py に載っていません")
    return problems


# {"責務":"リポジトリ全体の wire 検査を行い、見つかった問題の文を全部返す","処理":["train フォルダと serve_main.py が有るかを確かめる","wire の OP_NAME を集める","OP_NAME の重複・取り込み漏れ・LEARN_OPS 漏れを調べる","問題の文を一つの一覧にまとめる"],"引数":{"root":"リポジトリのルート"},"戻り値":{"型":"list","内容":"問題の文の一覧（無ければ空）"},"副作用":{"ファイル":"読むだけ","通信":"なし"},"エラー":{"フォルダ欠落":"train フォルダや serve_main.py が無い時は、その旨を問題の文として返す"}}
def run_checks(root):
    train = root / TRAIN_REL
    serve = train / SERVE_MAIN
    if not train.is_dir():
        return [f"train フォルダがありません: {train}"]
    if not serve.is_file():
        return [f"serve_main.py がありません: {serve}"]

    ops, problems = collect_ops(train)
    wire_names = [p.name for p in sorted(train.glob(WIRE_GLOB))]
    problems += find_duplicates(ops)
    problems += find_unimported(train, wire_names)
    problems += find_missing_learn_ops(ops, serve.read_text(encoding="utf-8"))
    return problems


# {"責務":"コマンドラインから検査を実行し、問題を一行ずつ表示して終了コードを返す","処理":["引数 --root を読む（省略時は既定のルート）","run_checks で問題を集める","問題を一行ずつ標準出力に出す","問題が無ければ「問題なし」を出す"],"引数":{"argv":"コマンドライン引数の一覧（省略時は sys.argv）"},"戻り値":{"型":"int","内容":"0 は問題なし、1 は問題あり"},"副作用":{"ファイル":"読むだけ","通信":"なし"},"エラー":{"引数の誤り":"argparse が終了コード 2 で終える"}}
def main(argv=None):
    parser = argparse.ArgumentParser(description="wire モジュールの整合を検査する")
    parser.add_argument("--root", type=pathlib.Path, default=None, help="リポジトリのルート（省略時は既定のルート）")
    args = parser.parse_args(argv)
    root = args.root.resolve() if args.root is not None else default_root()

    problems = run_checks(root)
    for line in problems:
        print(line)
    if problems:
        return 1
    print("問題なし")
    return 0


if __name__ == "__main__":
    sys.exit(main())
