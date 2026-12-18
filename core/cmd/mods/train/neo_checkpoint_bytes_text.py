# 判断: 1 MB＝1024×1024 バイトとし、小数 1 桁の四捨五入（.5 は切り上げ）を整数演算で行う。負の値は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "保存サイズ（バイト）を「N.N MB」の表示文字列にする", "処理": "1 MB＝1024×1024 バイトとして、小数 1 桁に四捨五入（.5 は切り上げ）した値を「N.N MB」の形で返す", "引数": {"size_bytes": "保存サイズ（バイト）。0 以上の int"}, "戻り値": "「N.N MB」形式の文字列", "エラー": {"TypeError": "size_bytes が int でない（bool を含む）", "ValueError": "size_bytes が負"}}
def neo_checkpoint_bytes_text(size_bytes: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(size_bytes, bool) or not isinstance(size_bytes, int):
        raise TypeError("size_bytes は int で指定してください")
    # 値の範囲を確認する
    if size_bytes < 0:
        raise ValueError("size_bytes は 0 以上である必要があります")
    # 小数 1 桁（0.1 MB 単位）に丸める。整数演算で .5 を切り上げる
    mb_unit = 1024 * 1024
    tenths = (size_bytes * 10 + mb_unit // 2) // mb_unit
    # 整数部と小数 1 桁に分けて表示する
    return f"{tenths // 10}.{tenths % 10} MB"
