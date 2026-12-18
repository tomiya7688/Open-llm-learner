# 判断: 純粋関数。副作用なし。


# {"責務": "常駐させるメモリの量を日本語の一行にする", "処理": "MB 単位の整数を「常駐 N MB」の形にする", "引数": {"mb": "常駐させるメモリ量（MB）。0 以上の int"}, "戻り値": "表示用の文字列（例: 常駐 512 MB）", "エラー": {"TypeError": "mb が int でない、または bool である", "ValueError": "mb が負"}}
def neo_resident_mb_text(mb: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(mb, bool) or not isinstance(mb, int):
        raise TypeError("mb は int で指定してください")
    # 負の量は拒否する
    if mb < 0:
        raise ValueError("mb は 0 以上である必要があります")
    return f"常駐 {mb} MB"
