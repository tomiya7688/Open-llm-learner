# 判断: 指標名は大文字小文字と前後の空白を正規化せず、許可リストに完全一致する時だけ ok とする。文字列以外は TypeError とする。
ALLOWED_EVAL_METRICS = ("loss", "perplexity", "accuracy")


# {"責務": "評価指標名が許可された指標かを検査する", "処理": "name が loss・perplexity・accuracy のいずれかに完全一致するか確かめ、結果を {ok, problems} の辞書で返す", "引数": {"name": "評価指標名。str"}, "戻り値": "一致すると {\"ok\": true, \"problems\": []}、不一致なら {\"ok\": false, \"problems\": [\"未知の指標\"]}", "エラー": {"TypeError": "name が str でない"}, "補足": "大文字小文字や前後の空白は正規化しない"}
def neo_eval_metric_name_check(name: str) -> dict:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 許可リストに完全一致するかを確認する
    if name in ALLOWED_EVAL_METRICS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未知の指標"]}
