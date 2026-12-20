"""表の 1 セルを CSV で安全に書けるように包む純粋関数を提供する。"""

# 特別扱いする文字の集合。カンマ・ダブルクォート・改行（LF と CR）を含むと引用符で囲む。
_SPECIAL_CHARS = (",", '"', "\n", "\r")


# {"責務": "1セルをCSVで安全に書けるように包む", "処理": "特殊文字を含むときだけ全体を二重引用符で囲み、中の二重引用符を二つ重ねる", "引数": "value は書き出すセルの文字列（str）", "戻り値": "CSV のセルとして書ける str", "エラー": "value が str でないとき TypeError", "補足": "副作用はなし。特殊文字を含まない値は変更せずそのまま返す"}
def escape_csv_cell(value):
    # 型が str 以外なら、黙って変換せず TypeError で知らせる
    if not isinstance(value, str):
        raise TypeError(
            "value は str である必要があります: " + type(value).__name__
        )
    # 特殊文字がなければそのまま返す
    if not any(ch in value for ch in _SPECIAL_CHARS):
        return value
    # 中の二重引用符は二つに重ねてから、全体を二重引用符で囲む
    doubled = value.replace('"', '""')
    return '"' + doubled + '"'
