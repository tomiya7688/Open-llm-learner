# 判断: 範囲外（ページ番号や総ページ数が 1 未満、または番号が総数を超える）は例外にせず {ok, problems} で返す。型違い（bool を含む）は TypeError とする。


# {"責務": "ページ番号が総ページ数の範囲内かを検査する", "処理": "index が 1 以上かつ total 以下、かつ total が 1 以上なら ok、外れていれば「ページ番号が範囲外」の problems を返す", "引数": {"index": "ページ番号。int", "total": "総ページ数。int"}, "戻り値": "{ok: bool, problems: list[str]}", "エラー": {"TypeError": "index または total が int でない（bool を含む）"}}
def neo_page_index_check(index: int, total: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 1 以上かつ総数以下なら有効とする
    if 1 <= index <= total and total >= 1:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ページ番号が範囲外"]}
