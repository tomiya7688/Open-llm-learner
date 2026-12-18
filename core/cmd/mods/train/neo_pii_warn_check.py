# 判断: 件数が 0 なら ok、1 以上なら ok を False にして problems に一件の警告を入れる。負の件数は ValueError、型違い（bool を含む）は TypeError とする。
# 判断の補足: 戻り値の形は仕様どおり {"ok": bool, "problems": list[str]} とする。


# {"責務": "個人情報の疑いの件数から検査結果と警告文を作る", "処理": "count が 0 なら ok を True、problems を空にする。1 以上なら ok を False にし、problems に「個人情報の疑い N 件」を一件入れる", "引数": {"count": "個人情報の疑いの件数。0 以上の int"}, "戻り値": "{\"ok\": 検査に通ったか, \"problems\": 警告文のリスト}", "エラー": {"TypeError": "count が int でない、または bool である", "ValueError": "count が負"}}
def neo_pii_warn_check(count: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 件数が 0 なら問題なし
    if count == 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [f"個人情報の疑い {count} 件"]}
