# 判断: 純粋関数。副作用なし。


# {"責務": "空の行数が全行数に対して多すぎないかを検査する", "処理": "空の行数が全行数以下なら ok とし、超えたら問題「空の行の割合が多い」を入れて返す", "引数": {"empty_count": "空の行数。0 以上の int（bool は不可）", "total_count": "全行数。1 以上の int（bool は不可）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "empty_count または total_count が int でない（bool を含む）", "ValueError": "empty_count が 0 未満、または total_count が 1 未満"}}
def neo_data_empty_ratio_check(empty_count: int, total_count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(empty_count, bool) or not isinstance(empty_count, int):
        raise TypeError("empty_count は int で指定してください")
    if isinstance(total_count, bool) or not isinstance(total_count, int):
        raise TypeError("total_count は int で指定してください")
    # 値の範囲を確認する
    if empty_count < 0:
        raise ValueError("empty_count は 0 以上である必要があります")
    if total_count < 1:
        raise ValueError("total_count は 1 以上である必要があります")
    # 空の行数が全行数を超えた時だけ問題にする
    if empty_count <= total_count:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["空の行の割合が多い"]}
