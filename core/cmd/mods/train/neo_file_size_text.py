# 判断: 1024 進で単位を選び、小数 1 桁は整数演算で四捨五入（.5 は切り上げ）する。1 KB 未満は B、GB を超える値も GB で表示する。負の値は ValueError、bool を含む型違いは TypeError とする。
# {"責務": "バイト数を人が読める容量の文字列にする", "処理": "1024 進で B・KB・MB・GB を選び、KB 以上は小数 1 桁に四捨五入して「N.N 単位」で返す", "引数": {"num_bytes": "バイト数（int）。0 以上"}, "戻り値": "容量の表示文字列（例: 「512 B」「1.5 KB」）", "エラー": {"TypeError": "num_bytes が int でない（bool を含む）", "ValueError": "num_bytes が負"}}
def neo_file_size_text(num_bytes: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(num_bytes, bool) or not isinstance(num_bytes, int):
        raise TypeError("num_bytes は int で指定してください")
    # 負のバイト数は表示できないため拒否する
    if num_bytes < 0:
        raise ValueError("num_bytes は 0 以上である必要があります")
    # 1 KB 未満はバイトのまま表示する
    if num_bytes < 1024:
        return f"{num_bytes} B"
    # 大きい単位から順に、最初に 1 以上となる単位を選ぶ
    units = [(1024 ** 3, "GB"), (1024 ** 2, "MB"), (1024, "KB")]
    for unit_size, unit_name in units:
        if num_bytes >= unit_size:
            # 小数 1 桁の値（十分の一単位）を整数演算で四捨五入（.5 は切り上げ）する
            tenths = (num_bytes * 10 + unit_size // 2) // unit_size
            return f"{tenths // 10}.{tenths % 10} {unit_name}"
    # 到達しないが、念のため B で返す
    return f"{num_bytes} B"
