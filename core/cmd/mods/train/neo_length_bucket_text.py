# 判断: 境界値は下限を含めて区切る。50 は「中くらい」、200 は「長い」に入る。負の長さは仕様外として ValueError にする。
# {"責務": "長さを三段階の日本語の区分名にする", "処理": "長さが 50 未満なら「短い」、200 未満なら「中くらい」、それ以上なら「長い」を返す", "引数": {"length": "長さ。0 以上の int"}, "戻り値": "「短い」「中くらい」「長い」のいずれかの文字列", "エラー": {"TypeError": "length が int でない（bool を含む）", "ValueError": "length が負"}}
def neo_length_bucket_text(length: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    # 負の長さは仕様外
    if length < 0:
        raise ValueError("length は 0 以上である必要があります")
    # 境界は下限を含めて判定する
    if length < 50:
        return "短い"
    if length < 200:
        return "中くらい"
    return "長い"
