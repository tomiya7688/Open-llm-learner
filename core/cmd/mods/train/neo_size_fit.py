# Neo のファイルが保存先の空きに余裕を持って収まるかを判定する純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 大きさと空きは int か float の有限な値で 0 以上のものだけを受け、bool・NaN・無限大は弾く
# 判断: 余裕の割合 margin は 0 より大きく 1 以下の値だけを受け、0 や 1 超えは ValueError にする
# 判断: 余裕の割合には既定値を置かず、呼び出し側が必ず引数で渡す（仕様どおり）
# 判断: 境界は size_mb ≤ free_mb × margin を満たせば True とし、ちょうど同じ値も収まると扱う

import math


# 数値の引数の型と範囲を確かめる（bool は数値とみなさない）
def _check_real(name: str, value, lower_exclusive: bool, upper_bound: float = None) -> None:
    # bool は int の一種だが、数値としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は int か float である必要があります")
    # NaN と無限大は有限な値ではないので弾く
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な値である必要があります: {value}")
    # 下限の判定（lower_exclusive が True なら 0 を含まない）
    if lower_exclusive:
        if value <= 0:
            raise ValueError(f"{name} は 0 より大きい必要があります: {value}")
    elif value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります: {value}")
    # 上限の判定（指定がある場合のみ）
    if upper_bound is not None and value > upper_bound:
        raise ValueError(f"{name} は {upper_bound} 以下である必要があります: {value}")


# {"責務":{"fits_disk":"ファイルの大きさが、保存先の空きに余裕の割合を掛けた量以下かを判定する"},
#  "処理":["size_mb と free_mb が int か float で有限かつ 0 以上か確かめる","margin が int か float で 0 より大きく 1 以下か確かめる","size_mb ≤ free_mb × margin なら True、超えていれば False を返す"],
#  "引数":{"size_mb":"ファイルの大きさ（MB、0 以上の有限な値）","free_mb":"保存先の空き（MB、0 以上の有限な値）","margin":"余裕の割合（0 より大きく 1 以下）。既定値は無く、必ず渡す"},
#  "戻り値":"収まるなら True、収まらないなら False（bool）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"いずれかの引数が int か float でない時（bool を含む）","ValueError":"値が有限でない、負である、margin が 0 以下または 1 を超える時"},
#  "補足":["margin に 1 を渡すと、空きをそのまま上限とする判定になる"]}
def fits_disk(size_mb: float, free_mb: float, margin: float) -> bool:
    # 3 つの引数を先に確かめ、不正な値で判定しない
    _check_real("size_mb", size_mb, lower_exclusive=False)
    _check_real("free_mb", free_mb, lower_exclusive=False)
    _check_real("margin", margin, lower_exclusive=True, upper_bound=1)
    # 余裕を掛けた空きに対して大きさを比べる
    return size_mb <= free_mb * margin
