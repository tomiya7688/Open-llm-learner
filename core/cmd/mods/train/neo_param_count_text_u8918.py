# 判断: 純粋関数。副作用なし。


# {"責務": "パラメータ数を日本語の短い表示にする", "処理": "1 万未満は「N 個」、1 億未満は「N.N 万個」、それ以上は「N.N 億個」にする。小数 1 桁は切り捨てで、整数演算で求める", "引数": {"count": "パラメータ数。0 以上の int"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が 0 未満"}}
def neo_param_count_text_u8918(count: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 1 万未満はそのまま個数で表す
    if count < 10000:
        return f"{count}個"
    # 1 億未満は万の単位で、小数 1 桁を切り捨てる（1 万 = 10000、0.1 万 = 1000）
    if count < 100000000:
        tenths = count // 1000
        return f"{tenths // 10}.{tenths % 10}万個"
    # 1 億以上は億の単位で、小数 1 桁を切り捨てる（0.1 億 = 10000000）
    tenths = count // 10000000
    return f"{tenths // 10}.{tenths % 10}億個"
