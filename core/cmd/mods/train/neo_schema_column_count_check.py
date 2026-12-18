# 判断: 項目数が 0 の場合は範囲外として problems に記録する（仕様の 1 以上 64 以下に合わないため）。負の値は仕様外の値として ValueError にする。型違い（bool を含む）は TypeError とする。
# {"責務": "スキーマの項目数が 1 以上 64 以下かを確認する", "処理": "項目数が 1 以上 64 以下なら ok、外れたら problems に「項目数の範囲外」を入れて返す", "引数": {"count": "項目数。0 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_schema_column_count_check(count: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 1 以上 64 以下なら ok、外れたら問題として記録する
    if 1 <= count <= 64:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["項目数の範囲外"]}
