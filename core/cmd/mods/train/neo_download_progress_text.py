# 判断: 割合は小数を切り捨てた整数パーセントにし、完了前に 100% と表示しない。サイズは 1024 進で、B・KB・MB・GB の順に大きい単位を選ぶ。

# {"責務": "取得の進み具合を「45%（1.2 GB / 2.7 GB）」の一行にする", "処理": "完了バイト数の割合を小数切り捨てで整数パーセントにし、完了数と総数をサイズ表記にして並べる", "引数": {"done": "完了バイト数。0 以上で total 以下の int", "total": "総バイト数。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "done または total が int でない（bool を含む）", "ValueError": "total が 1 未満、または done が 0 未満か total を超える"}}
def neo_download_progress_text(done: int, total: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(done, bool) or not isinstance(done, int):
        raise TypeError("done は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if done < 0 or done > total:
        raise ValueError("done は 0 以上 total 以下である必要があります")
    # 整数演算で小数を切り捨てる
    percent = done * 100 // total
    return f"{percent}%（{_size_text(done)} / {_size_text(total)}）"


# {"責務": "バイト数を 1024 進の見やすい単位の文字列にする", "処理": "GB, MB, KB の順に、値がその単位以上なら小数第1位の表記にする。それ以外は B の整数表記にする", "引数": {"n": "バイト数。0 以上の int"}, "戻り値": "単位つきの文字列", "エラー": {"補足": "入力の確認は呼び出し元で行う"}}
def _size_text(n: int) -> str:
    # 大きい単位から順に確かめる
    for unit, size in (("GB", 1024**3), ("MB", 1024**2), ("KB", 1024)):
        if n >= size:
            return f"{n / size:.1f} {unit}"
    return f"{n} B"
