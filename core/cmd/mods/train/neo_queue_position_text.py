# 判断: 順番と総数は int のみを受け付け、bool は数値として扱わない。範囲外（pos が total を超える等）は ValueError とする。


# {"責務": "待ち行列の順番を日本語の一行にする", "処理": "pos と total の型と範囲を確認し、「total 件中 pos 番目」の形で返す", "引数": {"pos": "順番（int、1 以上、total 以下）", "total": "総数（int、1 以上）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "pos または total が int でない（bool を含む）", "ValueError": "pos が 1 未満、total が 1 未満、または pos が total を超える"}}
def queue_position_text(pos: int, total: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(pos, bool) or not isinstance(pos, int):
        raise TypeError("pos は int で指定してください")
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    # 値の範囲を確認する
    if total < 1:
        raise ValueError("total は 1 以上である必要があります")
    if pos < 1:
        raise ValueError("pos は 1 以上である必要があります")
    if pos > total:
        raise ValueError("pos は total 以下である必要があります")
    return f"{total} 件中 {pos} 番目"
