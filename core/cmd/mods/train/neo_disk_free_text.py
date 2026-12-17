# 判断: 未指定（None）や数値以外、bool は TypeError、負または有限でない値は ValueError とする。1 GB 未満は MB に切り替えて整数に四捨五入し、1 GB 以上は GB を小数1桁に四捨五入する（.5 は切り上げ）。
import math
from decimal import Decimal, ROUND_HALF_UP

# MB 表記に切り替える境界（GB）。これ未満の値を MB で表す
_MB_THRESHOLD_GB = 1.0
# 1 GB あたりの MB 数（1024 進）
_MB_PER_GB = 1024


# {"責務": "空き容量を「空き 12.5 GB」または「空き 512 MB」の日本語一行にする", "処理": "値を検査し、1 GB 未満なら MB に換算して整数に四捨五入、それ以外は GB を小数1桁に四捨五入して表示文字列を作る", "引数": {"free_gb": "空き容量（GB）。0 以上の有限な int または float（bool は不可）"}, "戻り値": "「空き 12.5 GB」または「空き 512 MB」の形の文字列", "エラー": {"TypeError": "free_gb が int/float でない、または bool", "ValueError": "free_gb が負、または NaN や無限大"}}
def disk_free_text(free_gb: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    _check_free_gb_type(free_gb)
    value = float(free_gb)
    # 値の範囲を確認する（NaN と無限大は比較が意味を持たないため先に弾く）
    if not math.isfinite(value):
        raise ValueError("free_gb は有限な値である必要があります")
    if value < 0:
        raise ValueError("free_gb は 0 以上である必要があります")
    # 1 GB 未満は MB で表示する（MB は整数で表す）
    if value < _MB_THRESHOLD_GB:
        mb = _round_half_up(value * _MB_PER_GB, 0)
        return f"空き {mb} MB"
    # 1 GB 以上は GB を小数1桁で表示する
    gb = _round_half_up(value, 1)
    return f"空き {gb} GB"


# {"責務": "free_gb の型が数値（bool を除く int/float）であることを確認する", "処理": "bool と数値以外を TypeError で弾く", "引数": {"value": "検査する値"}, "戻り値": "なし（不正なら例外を送出する）", "エラー": {"TypeError": "数値でない、または bool"}}
def _check_free_gb_type(value: object) -> None:
    # bool は int の派生型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("free_gb は int または float で指定してください")


# {"責務": "数値を指定した小数桁に四捨五入して文字列にする", "処理": "repr 経由で Decimal にし（二進の誤差を避ける）、ROUND_HALF_UP で桁を揃えて文字列化する", "引数": {"value": "四捨五入する数値", "digits": "残す小数桁数（0 または 1）"}, "戻り値": "指定桁数の数字文字列", "エラー": {"TypeError": "なし", "ValueError": "なし"}}
def _round_half_up(value: float, digits: int) -> str:
    # 桁数に応じた量子化単位（digits=0 なら 1、digits=1 なら 0.1）
    quantum = Decimal(1).scaleb(-digits)
    rounded = Decimal(repr(value)).quantize(quantum, rounding=ROUND_HALF_UP)
    # 小数桁を固定して「12.0」のような末尾の 0 も残す
    return f"{rounded:.{digits}f}"
