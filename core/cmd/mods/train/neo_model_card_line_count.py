# 判断: 項目数は 0 件も有効とする。bool は整数として扱わず TypeError にする。負の値は ValueError とする。


# {"責務": "モデルカードの記載項目数を日本語の一行にする", "処理": "count が 0 以上の int であることを確かめ、「記載項目 N 件」の形で返す", "引数": {"count": "記載項目の数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def neo_model_card_line_count(count: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 負の件数を拒否する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    return f"記載項目 {count} 件"
