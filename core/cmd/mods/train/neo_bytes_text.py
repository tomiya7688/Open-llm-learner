# 判断: バイト数は 0 以上の int のみ受け付ける。1024 進で単位を選び、小数第1位は .5 を切り上げる。512 は「512 B」、1536 は「1.5 KB」。丸めで 1024 単位に達したら次の単位へ繰り上げ、末尾の .0 は残す。bool・float は TypeError、負数は ValueError とする。
# 単位は KB から TB までとし、それより大きい値も TB で表す。

# 内部: 1024 進の単位名（先頭は 1024 の 1 乗の KB）
_UNITS = ("KB", "MB", "GB", "TB")


# 内部: バイト数の型と範囲を確認する（bool は整数として扱わない）
def _check_size(n) -> None:
    # 型は int のみ許可し、bool と float を拒否する
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int で指定してください")
    # バイト数は負にならないので 0 以上だけを受け付ける
    if n < 0:
        raise ValueError("n は 0 以上である必要があります")


# 内部: 1024 の power 乗で割った値を小数第1位まで、.5 切り上げで整数（十分の一単位）にする
def _tenths(n: int, power: int) -> int:
    # 整数演算で求めて浮動小数点の誤差を避ける（floor(10n/base + 0.5) と同じ）
    base = 1024 ** power
    return (2 * 10 * n + base) // (2 * base)


# 内部: 十分の一単位の整数を「整数.小数 単位」の文字列にする
def _render(tenths: int, power: int) -> str:
    # 整数部と小数第1位に分けて、小数第1位は必ず 1 桁表示にする
    whole, frac = divmod(tenths, 10)
    return f"{whole}.{frac} {_UNITS[power - 1]}"


# {"責務": "バイト数を「512 B」「1.5 KB」「2.0 GB」の形の表示文字列にする", "処理": "型と範囲を検査し、1024 未満は B で表す。それ以外は 1024 進で単位を選び、小数第1位まで四捨五入（.5 切り上げ）する。丸めで 1024 単位に達したら次の単位へ繰り上げる", "引数": {"n": "バイト数。0 以上の int（bool 不可）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "n が int でない、または bool である", "ValueError": "n が負である"}}
def bytes_text(n: int) -> str:
    # 型と範囲を先に確認する
    _check_size(n)
    # 1024 未満はバイトのまま表示する
    if n < 1024:
        return f"{n} B"
    # 値に合う単位を選ぶ（TB を超えるものは TB のまま）
    power = 1
    while power < len(_UNITS) and n >= 1024 ** (power + 1):
        power += 1
    tenths = _tenths(n, power)
    # 丸めの結果が 1024 単位に達したら、次の単位で表示し直す
    if tenths // 10 >= 1024 and power < len(_UNITS):
        power += 1
        tenths = _tenths(n, power)
    return _render(tenths, power)
