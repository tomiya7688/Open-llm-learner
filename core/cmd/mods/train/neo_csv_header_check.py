# 判断: 列名の重複だけを問題とする。比較は文字列の完全一致で行い、大文字小文字や前後空白の違いは別の列名として扱う。空の list は確かめる対象がないため ValueError にする。


# {"責務": "CSV ヘッダの列名に重複がないか確かめる", "処理": "headers が空でない list[str] であることを確かめ、同じ列名が二つ以上あれば problems 付きの失敗を返す", "引数": {"headers": "ヘッダの列名の list（str の要素）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "headers が list でない、または要素が str でない", "ValueError": "headers が空の list"}}
def neo_csv_header_check(headers: list) -> dict:
    # 型を先に確認する
    if not isinstance(headers, list):
        raise TypeError("headers は list で指定してください")
    if any(not isinstance(name, str) for name in headers):
        raise TypeError("headers の要素は str で指定してください")
    # 空のヘッダは確かめる対象がないため拒否する
    if len(headers) == 0:
        raise ValueError("headers は 1 件以上必要です")
    # 集合の件数と比べて重複を判定する
    if len(set(headers)) == len(headers):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["重複した列名"]}
