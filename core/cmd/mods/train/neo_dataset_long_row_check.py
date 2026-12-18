# 判断: 純粋関数。副作用なし。


# {"責務": "最長の行が上限以下かを検査する", "処理": "最長の行が上限以下なら ok とし、超えたら問題「長すぎる行がある」を入れて返す", "引数": {"longest": "最長の行のトークン数。0 以上の int（bool は不可）", "limit": "上限のトークン数。1 以上の int（bool は不可）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "longest または limit が int でない（bool を含む）", "ValueError": "longest が負、または limit が 1 未満"}}
def neo_dataset_long_row_check(longest: int, limit: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(longest, bool) or not isinstance(longest, int):
        raise TypeError("longest は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if longest < 0:
        raise ValueError("longest は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら問題なし
    if longest <= limit:
        return {"ok": True, "problems": []}
    # 上限を超える行は問題にする
    return {"ok": False, "problems": ["長すぎる行がある"]}
