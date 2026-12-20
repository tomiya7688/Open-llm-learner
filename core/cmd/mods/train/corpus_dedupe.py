"""学習用テキストの行から重複を除く純粋関数を提供するモジュール。

X02 の build_rule_corpus が作った行の list を入力に使う想定。
出現順を保ち、先に出た行を残す。空白だけの行は除く。
標準ライブラリだけに依存する。
"""


# dedupe_lines
# {
#   "責務": "学習用テキストの行の list から、重複する行と空白だけの行を除いた list を作る。",
#   "処理": [
#     "lines が list か tuple でなければ ValueError にする（str は行の list とみなさない）。",
#     "各要素が str でなければ ValueError にする。",
#     "前後の空白だけからなる行（strip 後に空）は除く。",
#     "残った行を先頭から順に見て、初めて出た行だけを結果に入れる（出現順を保つ）。",
#     "行の内容は変えず、比較は文字列の完全一致で行う。"
#   ],
#   "引数": {
#     "lines": "学習用テキストの行の list または tuple。各要素は str。"
#   },
#   "戻り値": {
#     "result": "重複と空白だけの行を除いた行の list。入力が空なら空の list。"
#   },
#   "副作用": "なし。引数の lines は変更しない。",
#   "エラー": {
#     "ValueError": "lines が list・tuple でない場合、または要素に str でないものがある場合。"
#   },
#   "補足": "同じ入力なら必ず同じ出力になる。行の前後の空白は除かず、そのまま残す。"
# }
def dedupe_lines(lines: list[str]) -> list[str]:
    # 入力の形を先に確かめる。str は iterable だが行の list ではないため別に弾く。
    if not isinstance(lines, (list, tuple)):
        raise ValueError("lines は list または tuple で指定してください")

    # 既に出た行を覚えておき、同じ行の 2 回目以降を捨てる。
    seen: set[str] = set()
    result: list[str] = []
    for line in lines:
        if not isinstance(line, str):
            raise ValueError("lines の要素は str で指定してください")
        # 空白だけの行は学習に使えないので除く。
        if line.strip() == "":
            continue
        # 初めて出た行だけを残す。出現順は入力の順のまま保つ。
        if line in seen:
            continue
        seen.add(line)
        result.append(line)
    return result
