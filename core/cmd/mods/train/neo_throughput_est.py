# 読込の帯域から、1 秒あたりに処理できるトークン数の上限を見積もる純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: これは読込の帯域だけで決まる上限であり、計算の時間は含まない（計算が速くても、この値を超えては読み込めない）
# 判断: bytes_per_token は int（bool は不可）で 1 以上を要求する
# 判断: bandwidth_bytes_per_s は int か float（bool は不可）で、0 より大きく有限な値を要求する（NaN と無限大は不可）
# 判断: 戻り値は bandwidth ÷ bytes_per_token を小数第 2 位に丸めた float とする

from __future__ import annotations

import math


# {"責務":{"_check_int":"整数の引数の型と最小値を確かめる"},
#  "処理":["bool を含めて int か確かめ、違えば TypeError にする","最小値より小さければ ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値","minimum":"許される最小値"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"value が int でない時（bool を含む）","ValueError":"value が minimum より小さい時"},
#  "補足":["tokens_per_second_upper の bytes_per_token の確認に使う"]}
def _check_int(name: str, value, minimum: int) -> None:
    # bool は int の一種だが、量としては不正なので除く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(name + " は整数で指定してください")
    if value < minimum:
        raise ValueError(name + " は " + str(minimum) + " 以上で指定してください")


# {"責務":{"tokens_per_second_upper":"読込の帯域から、1 秒あたりのトークン数の上限を見積もる"},
#  "処理":["bytes_per_token が 1 以上の int か確かめる","bandwidth_bytes_per_s が 0 より大きく有限な数か確かめる","bandwidth ÷ bytes_per_token を求める","小数第 2 位に丸めて返す"],
#  "引数":{"bytes_per_token":"1 トークンあたりの読込量（バイト、1 以上）","bandwidth_bytes_per_s":"読込の帯域（バイト毎秒、0 より大きく有限）"},
#  "戻り値":{"tokens_per_second_upper":"1 秒あたりのトークン数の上限（float、小数第 2 位に丸めた値）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"bytes_per_token が int でない時（bool を含む）、bandwidth_bytes_per_s が int か float でない時（bool を含む）","ValueError":"bytes_per_token が 1 未満の時、bandwidth_bytes_per_s が 0 以下・NaN・無限大の時"},
#  "補足":["計算の時間は含まないため、実際の速さはこの値以下になる","見積もりの上限であり、実測の代わりにはならない"]}
def tokens_per_second_upper(bytes_per_token: int, bandwidth_bytes_per_s: float) -> float:
    # 1 トークンあたりの量を確かめる
    _check_int("bytes_per_token", bytes_per_token, 1)

    # 帯域の型と範囲を確かめる（NaN と無限大は有限でないので弾く）
    if isinstance(bandwidth_bytes_per_s, bool) or not isinstance(bandwidth_bytes_per_s, (int, float)):
        raise TypeError("bandwidth_bytes_per_s は int か float で指定してください")
    if not math.isfinite(bandwidth_bytes_per_s) or not (bandwidth_bytes_per_s > 0):
        raise ValueError("bandwidth_bytes_per_s は 0 より大きく有限な値で指定してください")

    # 帯域を 1 トークンあたりの量で割り、小数第 2 位に丸める
    return round(bandwidth_bytes_per_s / bytes_per_token, 2)
