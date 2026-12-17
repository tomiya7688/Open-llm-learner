# 判断: 0 は「0 ファイル」と表示する。負の値は ValueError、bool・float など int 以外は TypeError とする。未指定は引数必須のため呼び出し時に TypeError になる。


# {"責務": "ファイル数を日本語の表示文字列にする", "処理": "件数が 0 以上の int かを検査し、3 桁区切りの数字に「ファイル」を付ける", "引数": {"count": "ファイル数。0 以上の int（bool 不可）"}, "戻り値": "「12 ファイル」「1,234 ファイル」の形の文字列", "エラー": {"TypeError": "count が int でない（bool を含む）", "ValueError": "count が負"}}
def file_count_text(count: int) -> str:
    # bool は int の一種だが、True を 1 件として表示すると誤解を生むため先に拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # ファイル数に負の値は存在しないため、範囲外として ValueError にする
    # 0 件は正当な値なので、境界は 0 を含めて判定する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    # 3 桁区切りは書式指定子の「,」で行う
    # ロケールに依存しない固定の書式なので、どの環境でも同じ文字列になる
    # 「ファイル」の前は半角スペース 1 つで区切る（既存の表示と揃える）
    return f"{count:,} ファイル"
