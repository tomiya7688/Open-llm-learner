# 洗濯物の乾く時間（U5304）。生地の種類と湿度（パーセント）から、乾く時間（時間、小数第一位）を求める。
# 外部への通信・保存は行わない。
# 判断: 湿度の係数は 1 + (湿度 − 50) ÷ 100 をそのまま掛け、結果は float で返す（例: 2.0、1.4）。
import math
from fractions import Fraction

# 生地の種類ごとの基準の乾く時間（時間）
_BASE_HOURS = {"綿": Fraction(2), "化繊": Fraction(12, 10), "デニム": Fraction(3)}
# 受け付ける湿度の下限と上限（パーセント、両端を含む）
_MIN_HUMIDITY = 20
_MAX_HUMIDITY = 100


# {"責務":{"_exact_humidity":"湿度が数値で、20〜100 パーセントの有限の数かを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","範囲外を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる湿度（パーセント）"},
#  "戻り値":{"Fraction":"確かめた湿度を正確な有理数にしたもの"},
#  "エラー":"数値でない、有限でない、または 20〜100 パーセントの外の時は ValueError"}
def _exact_humidity(value):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("湿度は数値で指定してください")
    if not math.isfinite(value) or value < _MIN_HUMIDITY or value > _MAX_HUMIDITY:
        raise ValueError("湿度は 20〜100 パーセントの有限の数にしてください")
    return Fraction(repr(value))


# {"責務":{"laundry_dry_hours":"生地の種類と湿度から洗濯物の乾く時間（時間、小数第一位）を求める"},
#  "処理":["生地の種類が綿・化繊・デニムのいずれかか確かめる","湿度を範囲内か確かめる","係数 = 1 + (湿度 − 50) ÷ 100 を求める","基準の時間に係数を掛ける","小数第一位に四捨五入する"],
#  "引数":{"fabric":"生地の種類（「綿」「化繊」「デニム」）","humidity_pct":"湿度（パーセント、20〜100）"},
#  "戻り値":{"hours":"乾く時間（時間、小数第一位の float）"},
#  "エラー":"生地の種類が未知、または湿度が数値でない・範囲外の時は ValueError"}
def laundry_dry_hours(fabric, humidity_pct):
    if not isinstance(fabric, str) or fabric not in _BASE_HOURS:
        raise ValueError("生地の種類は「綿」「化繊」「デニム」のいずれかにしてください")
    humidity = _exact_humidity(humidity_pct)

    # 湿度が 50 パーセントより高ければ乾くのが遅くなり、低ければ早くなる係数
    factor = 1 + (humidity - 50) / 100
    hours = _BASE_HOURS[fabric] * factor

    # 小数第一位に四捨五入する（0.05 以上は切り上げ）
    tenths = math.floor(hours * 10 + Fraction(1, 2))
    return float(Fraction(tenths, 10))
