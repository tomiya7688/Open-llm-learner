# 判断: 純粋関数。副作用なし。
# {"責務":"隠れ層の幅が頭の数で割り切れるかを検査する","処理":"width を heads で割った余りが 0 なら ok にする。割り切れなければ problems に「頭の数で割り切れない」を 1 件入れる","引数":{"width":"隠れ層の幅。1 以上の int（bool は不可）","heads":"頭の数。1 以上の int（bool は不可）"},"戻り値":"ok（bool）と problems（list[str]）を持つ辞書","エラー":{"TypeError":"width または heads が int でない（bool を含む）","ValueError":"width または heads が 1 未満"}}
def neo_head_divisible_check(width: int, heads: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    if isinstance(heads, bool) or not isinstance(heads, int):
        raise TypeError("heads は int で指定してください")
    # 値の範囲を確認する（1 以上）
    if width < 1:
        raise ValueError("width は 1 以上である必要があります")
    if heads < 1:
        raise ValueError("heads は 1 以上である必要があります")
    # 割り切れれば ok、割り切れなければ問題を入れる
    if width % heads == 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["頭の数で割り切れない"]}
