"""日本語の文字数から読了時間（分）を見積もる純粋関数を提供します。"""


# {"責務": "日本語の文字数から読むのにかかる分数を切り上げで見積もる", "処理": "文字数を読速で割り、余りがあれば 1 分加える。整数演算で切り上げる", "引数": "char_count: int 0以上の文字数, chars_per_minute: int 1以上の読速（既定500）", "戻り値": "int 分数（0文字なら0）", "エラー": "char_countが負またはchars_per_minuteが1未満なら ValueError、型違いは TypeError", "補足": "bool は int の一種だが数値として扱わず TypeError にする。副作用なし"}
def estimate_reading_minutes(char_count, chars_per_minute=500):
    # 引数の型を先に確かめる（bool は int の一種なので除外する）
    if isinstance(char_count, bool) or not isinstance(char_count, int):
        raise TypeError("char_count は int で指定してください")
    if isinstance(chars_per_minute, bool) or not isinstance(chars_per_minute, int):
        raise TypeError("chars_per_minute は int で指定してください")

    # 値の範囲を確かめる
    if char_count < 0:
        raise ValueError("char_count は 0 以上で指定してください")
    if chars_per_minute < 1:
        raise ValueError("chars_per_minute は 1 以上で指定してください")

    # 整数演算で切り上げる（浮動小数点の誤差を避ける）
    return (char_count + chars_per_minute - 1) // chars_per_minute
