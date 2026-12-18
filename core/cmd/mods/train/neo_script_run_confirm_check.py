# 判断: 実行の確認は bool だけを受け付ける。1 や文字列の「はい」は bool として扱わず TypeError とする。
# {"責務": "スクリプト実行の確認があるかを確認する", "処理": "confirmed が True なら ok を True にし、False なら problems に「実行の確認がない」を入れる", "引数": {"confirmed": "実行の確認（bool）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "confirmed が bool でない"}, "副作用": "なし"}
def neo_script_run_confirm_check(confirmed: bool) -> dict:
    # 型を先に確認する（bool 以外は確認として扱わない）
    if not isinstance(confirmed, bool):
        raise TypeError("confirmed は bool で指定してください")
    # 確認があれば ok、無ければ問題として記録する
    if confirmed:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["実行の確認がない"]}
