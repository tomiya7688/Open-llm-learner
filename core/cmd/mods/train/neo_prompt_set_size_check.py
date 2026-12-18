# 判断: 件数が最小件数に届かない場合は ok を False にして problems に理由を入れる。件数が負、または最小件数が 1 未満は仕様外として ValueError にする。
# {"責務": "プロンプト集合の件数が最小件数を満たすか確認する", "処理": "件数と最小件数の型と範囲を確認し、件数が最小件数以上なら ok、未満なら problems に理由を入れて返す", "引数": {"count": "プロンプトの件数。0 以上の int", "min_count": "必要な最小件数。1 以上の int"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "count または min_count が int でない（bool を含む）", "ValueError": "count が負、または min_count が 1 未満"}}
def neo_prompt_set_size_check(count: int, min_count: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(min_count, bool) or not isinstance(min_count, int):
        raise TypeError("min_count は int で指定してください")
    # 仕様外の値は例外にする
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if min_count < 1:
        raise ValueError("min_count は 1 以上である必要があります")
    # 件数が最小件数以上なら ok、未満なら理由を記録する
    problems: list[str] = []
    if count < min_count:
        problems.append(f"件数 {count} が最小件数 {min_count} に届いていません")
    return {"ok": not problems, "problems": problems}
