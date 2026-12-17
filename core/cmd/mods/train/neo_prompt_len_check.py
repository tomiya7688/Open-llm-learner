# 判断: 文字数の許容範囲は 1 以上 8000 以下とする。範囲外は例外にせず problems で返す。型違い（bool を含む）は TypeError とする。
MIN_LEN = 1
MAX_LEN = 8000


# {"責務": "入力文の文字数が許容範囲内か判定する", "処理": "文字数が 1 以上 8000 以下なら正常、外れていれば「文字数が範囲外」の問題を problems に入れる", "引数": {"length": "入力文の文字数。int"}, "戻り値": "ok と problems を持つ辞書（problems は文字列のリスト）", "エラー": {"TypeError": "length が int でない（bool を含む）"}}
def check_prompt_len(length: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    # 範囲内なら正常、範囲外なら問題を返す
    if MIN_LEN <= length <= MAX_LEN:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["文字数が範囲外"]}
