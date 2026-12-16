# 周波数の換算（U4814）。周波数と単位（kHz・MHz・GHz）から、ヘルツの値と波長（メートル）を求める。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 判断: 受け付ける単位は kHz・MHz・GHz の三つだけとし、Hz など他の単位は未知として拒否する。
#       周波数は 0 より大きい値だけを受け付ける。波長は真空中の光速（299,792,458 m/s）から求める。
import math
from decimal import Decimal

# 単位ごとのヘルツへの倍率
_UNIT_TO_HZ = {
    "kHz": Decimal("1000"),
    "MHz": Decimal("1000000"),
    "GHz": Decimal("1000000000"),
}
# 真空中の光速（メートル毎秒）
_LIGHT_SPEED = Decimal("299792458")


# {"責務":{"_to_decimal":"数値を検査し、誤差の少ない Decimal に変換する"},
#  "処理":["bool・文字列・None を拒否する","nan と inf を拒否する","str() を経由して Decimal にする"],
#  "引数":{"value":"検査する値","name":"エラー文に使う項目名"},
#  "戻り値":{"Decimal":"検査済みの値"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _to_decimal(value, name):
    # bool は int の一種だが、数値の指定としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return Decimal(str(value))


# {"責務":{"frequency_convert":"周波数をヘルツに直し、波長を求める"},
#  "処理":["単位が kHz・MHz・GHz のいずれかか確かめる","周波数を検査し、0 より大きいか確かめる","単位の倍率でヘルツに直す","光速をヘルツで割って波長を求める"],
#  "引数":{"value":"周波数の数（0 より大きい）","unit":"単位の文字列（kHz・MHz・GHz のいずれか）"},
#  "戻り値":{"dict":"{\"ヘルツ\": ヘルツの値, \"波長\": 波長（メートル）}"},
#  "副作用":"なし",
#  "エラー":"未知の単位、周波数が 0 以下、または数値でない時は ValueError"}
def frequency_convert(value, unit):
    # 単位は文字列で、表に無いもの（Hz など）は拒否する
    if not isinstance(unit, str) or unit not in _UNIT_TO_HZ:
        raise ValueError("単位は kHz・MHz・GHz のいずれかで指定してください")
    number = _to_decimal(value, "周波数")
    if number <= 0:
        raise ValueError("周波数は 0 より大きい値で指定してください")
    hz = number * _UNIT_TO_HZ[unit]
    wavelength = _LIGHT_SPEED / hz
    return {"ヘルツ": float(hz), "波長": float(wavelength)}
