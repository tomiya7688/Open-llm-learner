# 判断: 小数桁数は int の 0〜6 だけを許可する。bool は整数として扱わず TypeError とする。範囲外は検査結果として返し、例外にはしない。
# {"責務": "小数桁数が表示の許容範囲にあるかを検査する", "処理": "int であることを確認し、0 以上 6 以下なら問題なしを、外れていれば問題一覧を返す", "引数": {"digits": "小数桁数。int"}, "戻り値": "{ok, problems} の dict。範囲内は ok が true で problems は空、範囲外は ok が false で problems に「桁数が範囲外」を入れる", "エラー": {"TypeError": "digits が int でない、または bool である"}, "補足": "範囲外は例外にせず検査結果として返す"}
def rounding_digits_check(digits: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(digits, bool) or not isinstance(digits, int):
        raise TypeError("digits は int で指定してください")
    # 0 以上 6 以下かを確認する
    if 0 <= digits <= 6:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["桁数が範囲外"]}
