# 判断: 単位が「件」なら「N 件」、それ以外は「N 件の単位」にする。件数の負は ValueError、単位の空文字と空白のみは ValueError、型違い（bool を含む）は TypeError とする。
# {"責務": "件数と単位を日本語の数量表示にする", "処理": "単位が「件」なら「N 件」、それ以外は「N 件の単位」の文字列を返す", "引数": {"count": "件数（int）。0 以上", "unit": "単位（str）。空でない文字列"}, "戻り値": "数量の表示文字列", "エラー": {"TypeError": "count が int でない（bool を含む）、または unit が str でない", "ValueError": "count が負、または unit が空文字・空白のみ"}}
def neo_count_plural_text(count: int, unit: str) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if not isinstance(unit, str):
        raise TypeError("unit は str で指定してください")
    # 範囲と空の入力を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if unit.strip() == "":
        raise ValueError("unit は空でない文字列である必要があります")
    # 単位が「件」の場合は重ねず「N 件」にする
    if unit == "件":
        return f"{count} 件"
    return f"{count} 件の{unit}"
