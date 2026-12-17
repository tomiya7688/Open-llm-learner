# 判断: ラベル件数は 2 件未満だと分類として成り立たないため、2 以上を ok とする。負の値も未満として ok:false にする。bool は TypeError とする。
# {"責務": "ラベル件数が 2 件以上かを検査する", "処理": "count が int（bool は不可）か確認し、2 以上なら ok:true、未満なら ok:false と問題文を返す", "引数": {"count": "ラベル件数。int（bool は不可）"}, "戻り値": "ok（bool）と problems（list）を持つ dict", "エラー": {"TypeError": "count が int でない、または bool"}}
def neo_label_count_check(count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 2 件以上かを確認する
    if count >= 2:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ラベルが 2 件未満"]}
