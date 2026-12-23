# 学習MODの LEARN_OPS の書式を検査する。core/cmd/mods/train/serve_main.py を ast で読み（import はしない）、要素の文字列・名前の形式・重複・構文を確かめる。問題が無ければ exit 0、あれば問題を一行ずつ出して exit 1 を返す。
# {"責務":{"check_learn_ops":"LEARN_OPS の代入を ast で読み、書式の問題を一覧にする","main":"コマンドライン引数で対象ファイルを選び、結果を表示して終了コードを返す"},
#  "処理":["対象ファイルを読み、ast で構文木を作る（構文エラーならその行を報告して終わる）","LEARN_OPS = (...) の最初の tuple と LEARN_OPS = LEARN_OPS + (...) の各代入を見る","各要素が文字列の定数かを確かめ、違えば行番号を出す","文字列の名前が ^[a-z][a-z0-9_]*$ に合うかを確かめる","ファイル全体で名前の重複を調べ、重複ごとに名前と先の行を出す"],
#  "補足":"書式の検査だけを行い、op が trainer.OPS に実在するかは見ない。文字列の隣接（引用符の欠けた連結）は一つの文字列になるため、この検査では検出できない。"}
import ast
import pathlib
import re
import sys

DEFAULT_PATH = pathlib.Path(__file__).resolve().parents[2] / "core" / "cmd" / "mods" / "train" / "serve_main.py"
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")


# {"責務":{"learn_ops_tuple":"代入の右辺から、要素を並べた tuple の要素列を取り出す（対象外の形は None）"},"処理":["右辺が tuple の時はその要素を返す","右辺が LEARN_OPS + (...) の形の時は右側の tuple の要素を返す","どちらでもない時は None を返す"],"引数":{"value":"代入の右辺の ast ノード"},"戻り値":{"要素列":"ast のノードの list。対象外は None"}}
def learn_ops_tuple(value):
    # 最初の LEARN_OPS = (...) も LEARN_OPS = LEARN_OPS + (...) も、要素を並べた tuple だけを対象にする
    if isinstance(value, ast.Tuple):
        return value.elts
    if (
        isinstance(value, ast.BinOp)
        and isinstance(value.op, ast.Add)
        and isinstance(value.left, ast.Name)
        and value.left.id == "LEARN_OPS"
        and isinstance(value.right, ast.Tuple)
    ):
        return value.right.elts
    return None


# {"責務":{"check_source":"LEARN_OPS の書式を検査し、問題の文字列を行順に返す"},"処理":["ast.parse で構文木を作り、失敗したら構文エラーを一件返す","モジュール直下の LEARN_OPS への代入を順に読む","最初の tuple の代入だけを対象にする（以後の tuple 形の代入は無視する）","各要素を文字列の定数、名前の形式、重複の順に調べる"],"引数":{"source":"検査する Python のソース文字列","label":"問題の表示に使うファイル名"},"戻り値":{"問題の一覧":"一件が一行の文字列の list。問題が無ければ空の list"},"エラー":{"構文エラー":"ソースが Python として解析できない時は、その行の問題を一件だけ返す"},"補足":"重複は最初に現れた行を先の行として示す。"}
def check_source(source, label="serve_main.py"):
    try:
        tree = ast.parse(source, filename=label)
    except SyntaxError as err:
        return [f"{label}:{err.lineno}: 構文エラー: {err.msg}"]

    problems = []
    first_seen = {}
    tuple_seen = False
    for stmt in tree.body:
        if not isinstance(stmt, ast.Assign):
            continue
        if len(stmt.targets) != 1 or not isinstance(stmt.targets[0], ast.Name):
            continue
        if stmt.targets[0].id != "LEARN_OPS":
            continue
        elts = learn_ops_tuple(stmt.value)
        if elts is None:
            continue
        # 最初の tuple 形の代入（LEARN_OPS = (...)）だけを対象にする
        if isinstance(stmt.value, ast.Tuple):
            if tuple_seen:
                continue
            tuple_seen = True
        for elt in elts:
            line = elt.lineno
            if not (isinstance(elt, ast.Constant) and isinstance(elt.value, str)):
                problems.append(f"{label}:{line}: 要素が文字列の定数ではありません")
                continue
            name = elt.value
            if not NAME_RE.match(name):
                problems.append(f"{label}:{line}: 名前の形式が不正です: {name!r}")
            if name in first_seen:
                problems.append(f"{label}:{line}: 重複: {name}（先の行 {first_seen[name]}）")
            else:
                first_seen[name] = line
    return problems


# {"責務":{"check_file":"ファイルを読み、LEARN_OPS の書式の問題を返す"},"処理":["ファイルを UTF-8 で読む","読めない時はその理由を一件返す","読めた時は check_source に渡す"],"引数":{"path":"検査するファイルのパス"},"戻り値":{"問題の一覧":"一件が一行の文字列の list。問題が無ければ空の list"},"エラー":{"読込失敗":"ファイルが無い・読めない時は、その理由を一件返す"}}
def check_file(path):
    try:
        source = pathlib.Path(path).read_text(encoding="utf-8")
    except OSError as err:
        return [f"{path}: 読めません: {err}"]
    return check_source(source, label=str(path))


# {"責務":{"main":"対象ファイル（省略時は既定のパス）を検査し、結果を表示して終了コードを返す"},"処理":["引数が一つあればそれを対象にし、無ければ既定のパスを使う","check_file で問題を集める","問題があれば一行ずつ表示して 1 を返す","問題が無ければ「問題なし」を表示して 0 を返す"],"引数":{"argv":"コマンドラインの引数の list（先頭はプログラム名）"},"戻り値":{"終了コード":"問題なしは 0、問題ありまたは読込失敗は 1"},"副作用":{"標準出力":"問題の一覧、または「問題なし」を出す"}}
def main(argv):
    path = pathlib.Path(argv[1]) if len(argv) > 1 else DEFAULT_PATH
    problems = check_file(path)
    if problems:
        for problem in problems:
            print(problem)
        return 1
    print("問題なし")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
