# neo_call の許可リストを一覧表示する CLI。neo_call_op.py の _ALLOWED_NAMES を使い、標準ライブラリのみ。
# 判断: 一覧は並べ替えて 1 行に 1 件ずつ出し、最後の行に件数を出す。引数は取らず、余計な引数は使い方を出して終える。
import sys

from neo_call_op import _ALLOWED_NAMES


# {"責務": "許可リストの名前を 1 行に 1 件ずつ標準出力へ出し、最後に件数を出す", "処理": "_ALLOWED_NAMES を並べ替えて 1 行ずつ print し、件数を「合計 N 件」の行で最後に print する", "引数": {}, "戻り値": "出した名前の件数（int）", "副作用": "標準出力へ書く。ファイルは読み書きしない"}
def neo_call_list() -> int:
    # 並べ替えて出すので、実行のたびに同じ出力になる
    names = sorted(_ALLOWED_NAMES)
    for name in names:
        print(name)
    print("合計 " + str(len(names)) + " 件")
    return len(names)


# {"責務": "コマンドラインの引数を確かめ、許可リストの一覧を出す", "処理": "引数が無ければ neo_call_list を呼ぶ。引数があれば使い方を標準エラーへ出し、終了コード 2 を返す", "引数": {"argv": "コマンドライン引数の list（str）。通常は sys.argv[1:]"}, "戻り値": "終了コード（int）。正常は 0、引数が余計な時は 2"}
def main(argv: list) -> int:
    # 引数なしだけを受け付ける
    if argv:
        print("使い方: python3 neo_call_list.py（引数は取りません）", file=sys.stderr)
        return 2
    neo_call_list()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
