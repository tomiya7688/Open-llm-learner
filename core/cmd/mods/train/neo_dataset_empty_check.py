# 判断: 純粋関数。副作用なし。


# {"責務": "データの行数が空でないかを検査する", "処理": "行数が 1 以上なら ok とし、0 なら問題「データが空」を入れて返す", "引数": {"line_count": "行数。0 以上の int（bool は不可）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "line_count が int でない（bool を含む）", "ValueError": "line_count が負"}}
def neo_dataset_empty_check(line_count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(line_count, bool) or not isinstance(line_count, int):
        raise TypeError("line_count は int で指定してください")
    # 範囲を確認する
    if line_count < 0:
        raise ValueError("line_count は 0 以上である必要があります")
    # 1 行以上あれば問題なし
    if line_count >= 1:
        return {"ok": True, "problems": []}
    # 0 行は空のデータとして問題にする
    return {"ok": False, "problems": ["データが空"]}
