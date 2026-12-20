"""行の文字数による絞り込みを行う純粋関数を提供するモジュール。

学習データの行から、長すぎる行や短すぎる行を除くために使う。
画面・学習本体からは呼び出さず、単体で検査できる処理だけを持つ。
標準ライブラリのみに依存する。
"""


# filter_lines_by_length
# {
#   "責務": "行のリストから、文字数が指定の範囲内にある行だけを取り出す。",
#   "処理": "引数を検証したのち、各行の len が min_chars 以上 max_chars 以下なら残し、入力の順序を保つ。",
#   "引数": {
#     "lines": "絞り込む対象の行のリスト（各要素は str）。",
#     "min_chars": "残す行の文字数の下限（0 以上の int、bool 不可）。",
#     "max_chars": "残す行の文字数の上限（0 以上の int、bool 不可、min_chars 以上）。"
#   },
#   "戻り値": {
#     "result": "範囲内の行だけを入力順に並べた新しいリスト。該当が無ければ空のリスト。"
#   },
#   "フィールド": "なし。",
#   "副作用": "なし。引数の lines は変更しない。",
#   "エラー": "min_chars > max_chars、負の値は ValueError。lines が list でない、要素が str でない、min_chars / max_chars が int でない（bool 含む）場合は TypeError。",
#   "補足": "len は文字数（コードポイント数）で数える。bool は int の部分型だが不正として扱う。"
# }
def filter_lines_by_length(lines: list[str], min_chars: int, max_chars: int) -> list[str]:
    # 型の検証を先に行い、不正な入力は長さの判定に入れない。
    if not isinstance(lines, list):
        raise TypeError("lines は list で指定してください")
    for line in lines:
        if not isinstance(line, str):
            raise TypeError("lines の要素は str で指定してください")
    if isinstance(min_chars, bool) or not isinstance(min_chars, int):
        raise TypeError("min_chars は int で指定してください")
    if isinstance(max_chars, bool) or not isinstance(max_chars, int):
        raise TypeError("max_chars は int で指定してください")

    # 値の検証は型の後に行い、範囲の矛盾と負の値を ValueError にする。
    if min_chars < 0 or max_chars < 0:
        raise ValueError("min_chars と max_chars は 0 以上で指定してください")
    if min_chars > max_chars:
        raise ValueError("min_chars は max_chars 以下で指定してください")

    # 入力の順序を保ったまま、範囲内の行だけを新しいリストに集める。
    result: list[str] = []
    for line in lines:
        if min_chars <= len(line) <= max_chars:
            result.append(line)
    return result
