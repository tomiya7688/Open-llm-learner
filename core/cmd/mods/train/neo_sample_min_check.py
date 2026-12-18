# 判断: 件数が最小と同じなら ok とする。件数が足りない時は例外ではなく problems で返す。bool は整数として扱わない。


# {"責務": "件数が最小件数以上かを判定する", "処理": "型と範囲を検査し、件数が最小件数未満なら problems に「件数が最小に届かない」を入れる", "引数": {"count": "件数（0 以上の int）", "minimum": "最小件数（1 以上の int）"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題を説明する文字列の列}", "エラー": {"TypeError": "count または minimum が int でない（bool を含む）", "ValueError": "count が負、または minimum が 1 未満"}}
def neo_sample_min_check(count: int, minimum: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(minimum, bool) or not isinstance(minimum, int):
        raise TypeError("minimum は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if minimum < 1:
        raise ValueError("minimum は 1 以上である必要があります")
    # 最小件数と同じ件数は ok とする
    if count >= minimum:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["件数が最小に届かない"]}
