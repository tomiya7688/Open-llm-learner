# 判断: 文字数は Python の len（コードポイント数）で数える。1 以上 125 以下なら ok とし、範囲外は problems に理由を入れる。型違いは TypeError とする。


# {"責務": "代替文の文字数が許容範囲かを検査する", "処理": "代替文の文字数が 1 以上 125 以下なら ok を True にし、外れたら problems に「代替文の長さ」を入れる", "引数": {"alt_text": "代替文（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "alt_text が str でない"}}
def neo_alt_text_len_check(alt_text: str) -> dict:
    # 型を先に確認する
    if not isinstance(alt_text, str):
        raise TypeError("alt_text は str で指定してください")
    # 文字数が 1 以上 125 以下なら問題なし
    if 1 <= len(alt_text) <= 125:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["代替文の長さ"]}
