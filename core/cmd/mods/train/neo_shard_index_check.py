# 判断: 範囲外の番号は例外にせず problems で返す。総数が 1 未満の時は分割として成り立たないため ValueError とする。型違い（bool を含む）は TypeError とする。


# {"責務": "分割番号が分割の総数の範囲内かを確認する", "処理": "index が 0 以上 total 未満なら ok を True、外れていれば ok を False と「範囲外」を problems に入れて返す", "引数": {"index": "分割番号（int）", "total": "分割の総数（int）。1 以上"}, "戻り値": "ok（bool）と problems（list）を持つ辞書", "エラー": {"TypeError": "index か total が int でない（bool を含む）", "ValueError": "total が 1 未満"}}
def shard_index_check(index: int, total: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    # 0 以上 total 未満なら範囲内とする
    if 0 <= index < total:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["範囲外"]}
