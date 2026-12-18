# 判断: 件数が上限と等しい場合は ok とする。件数が負、または上限が 1 未満は仕様外の値として ValueError にし、上限超過は problems に記録する。型違い（bool を含む）は TypeError とする。
# {"責務": "取り込む件数が上限以下かを確認する", "処理": "件数が上限以下なら ok、超えたら problems に「取り込み上限超過」を入れて返す", "引数": {"count": "取り込む件数。0 以上の int", "limit": "取り込みの上限。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "count または limit が int でない（bool を含む）", "ValueError": "count が負、または limit が 1 未満"}}
def neo_import_limit_check(count: int, limit: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if limit < 1:
        raise ValueError("limit は 1 以上である必要があります")
    # 上限以下なら ok、超えたら問題として記録する
    if count <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["取り込み上限超過"]}
