# 判断: 純粋関数。副作用なし。
# 長さは 0 以上、上限は 1 以上の int に限り、範囲外は ValueError とする。超過は problems で返す。

# 説明文の長さが上限を超えた時に入れる問題の文
_TOO_LONG_PROBLEM = "説明が長い"


# {"責務": "説明文の長さが上限以下かを確かめる", "処理": "長さが上限以下なら ok。超えたら「説明が長い」を problems に入れる", "引数": {"length": "説明文の長さ（字）。0 以上の int", "limit": "上限（字）。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の dict", "エラー": {"TypeError": "length または limit が int でない（bool を含む）", "ValueError": "length が負、または limit が 0 以下"}}
def neo_caption_length_check_u9004(length: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(length, bool) or not isinstance(length, int):
        raise TypeError("length は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if length < 0:
        raise ValueError("length は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限を超えたものを問題として集める
    problems = []
    if length > limit:
        problems.append(_TOO_LONG_PROBLEM)
    return {"ok": not problems, "problems": problems}
