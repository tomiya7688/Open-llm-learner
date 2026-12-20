"""規則表の行を指定した列で並び替える純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる並び替えだけを持つ。
標準ライブラリのみに依存する。
"""

# 並び替えに使ってよい列名の集合。
_ALLOWED_KEYS = ("rule_kind", "target")


# sort_rule_rows
# {
#   "責務": "規則表の行を rule_kind か target の値で昇順に並べ替えた新しい list を返す。",
#   "処理": "rows の各行を、指定した key の値で安定ソートする。同じ値の行は入力の順を保つ。元の list と各 dict は変更しない。",
#   "引数": {
#     "rows": "規則表の行の list。各要素は dict で、key の列を持つ。",
#     "key": "並び替えに使う列名。\"rule_kind\" か \"target\" のみ。"
#   },
#   "戻り値": "並び替えた新しい list。要素の dict は入力と同じ物を指す（浅いコピー）。",
#   "副作用": "なし。rows を並び替えず、新しい list を作って返す。",
#   "エラー": "rows が list でない、または要素が dict でない場合は TypeError。key が \"rule_kind\" か \"target\" 以外（文字列でない値を含む）の場合は ValueError。",
#   "補足": "検査の順は rows、要素、key。key の列を持たない行は KeyError になる。値の型が混ざると比較できず TypeError になる。"
# }
def sort_rule_rows(rows: list[dict], key: str) -> list[dict]:
    # 行の形を先に検査し、不正な入力は並び替えに入れない。
    if not isinstance(rows, list):
        raise TypeError("rows は list でなければなりません。")
    for row in rows:
        if not isinstance(row, dict):
            raise TypeError("rows の要素は dict でなければなりません。")
    # 許されない key は ValueError にする（文字列以外も含む）。
    if not isinstance(key, str) or key not in _ALLOWED_KEYS:
        raise ValueError("key は \"rule_kind\" か \"target\" のみ指定できます。")
    # sorted は安定ソートで、新しい list を返すため元の rows は変わらない。
    return sorted(rows, key=lambda row: row[key])
