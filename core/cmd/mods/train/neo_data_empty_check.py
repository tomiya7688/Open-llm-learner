# 判断: 純粋関数。副作用なし。


# {"責務": "データ内の空の行が無いかを検査する", "処理": "空の行数が 0 なら ok とし、1 以上なら問題「空の行がある」を入れて返す", "引数": {"empty_count": "空の行数。0 以上の int（bool は不可）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "empty_count が int でない（bool を含む）", "ValueError": "empty_count が 0 未満"}}
def neo_data_empty_check(empty_count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(empty_count, bool) or not isinstance(empty_count, int):
        raise TypeError("empty_count は int で指定してください")
    # 値の範囲を確認する
    if empty_count < 0:
        raise ValueError("empty_count は 0 以上である必要があります")
    # 空の行が 1 つでもあれば問題にする
    if empty_count == 0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["空の行がある"]}
