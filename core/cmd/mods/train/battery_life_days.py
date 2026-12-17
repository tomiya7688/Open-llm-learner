# 判断: 消費電流の下限は 1 ミリアンペア、使用時間は 0 より大きく 24 時間以下、容量は 0 より大きい数とする。
# 結果は小数第一位で切り捨てる（設計書どおり）。外部への通信・ファイルI/Oは行わない。
import math
from fractions import Fraction

# 実際の効率（容量のうち使える割合）
_EFFICIENCY = Fraction(4, 5)

# 表示に付ける単位
UNIT = "日"


# {"責務":{"_exact_number":"値が int または float で有限であることを確かめ、正確な有理数で返す"},
#  "処理":["bool と数値以外を拒否する","nan と無限大を拒否する","repr の文字列から Fraction に直す（浮動小数の誤差を避けるため）"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"Fraction":"確かめた値を正確な有理数にしたもの"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _exact_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(name + "は有限の数で指定してください")
    return Fraction(repr(value))


# {"責務":{"battery_life_days":"電池の容量・機器の消費電流・一日の使用時間から、電池の持つ日数を小数第一位の切り捨てで求める"},
#  "処理":["容量を 0 より大きい数として確かめる","消費電流を 1 以上の数として確かめる","使用時間を 0 より大きく 24 以下として確かめる","容量 × 0.8 ÷ 消費電流 ÷ 使用時間を正確に求める","小数第一位で切り捨てる"],
#  "引数":{"capacity_mah":"電池の容量（ミリアンペア時、0 より大きい）","current_ma":"機器の消費電流（ミリアンペア、1 以上）","hours_per_day":"一日の使用時間（時間、0 より大きく 24 以下）"},
#  "戻り値":{"days":"電池の持つ日数（日、小数第一位まで）"},
#  "エラー":"容量・消費電流・使用時間が範囲外、または数値でない時は ValueError"}
def battery_life_days(capacity_mah, current_ma, hours_per_day):
    # 容量を正の数として確かめる
    capacity = _exact_number(capacity_mah, "容量")
    if capacity <= 0:
        raise ValueError("容量は 0 より大きくしてください")

    # 消費電流は 1 ミリアンペア以上
    current = _exact_number(current_ma, "消費電流")
    if current < 1:
        raise ValueError("消費電流は 1 ミリアンペア以上にしてください")

    # 一日の使用時間は 0 より大きく 24 時間以下
    hours = _exact_number(hours_per_day, "一日の使用時間")
    if hours <= 0 or hours > 24:
        raise ValueError("一日の使用時間は 0 より大きく 24 時間以下にしてください")

    # 日数を正確な有理数で求める（浮動小数の誤差で切り捨て結果がずれないように）
    days = capacity * _EFFICIENCY / current / hours

    # 小数第一位で切り捨てる（十分の一の単位にした整数を求めてから戻す）
    tenths = math.floor(days * 10)
    return float(Fraction(tenths, 10))


# {"責務":{"format_days":"電池の持つ日数を表示用の文字列（例: 3.2日）にする"},
#  "処理":["日数を数値として確かめる","小数第一位までの文字列にして単位を付ける"],
#  "引数":{"days":"表示する日数（数値）"},
#  "戻り値":{"text":"表示用の文字列"},
#  "エラー":"数値でない時は ValueError"}
def format_days(days):
    # 数値でない値（文字列など）は表示しない
    if isinstance(days, bool) or not isinstance(days, (int, float)):
        raise ValueError("日数は数値で指定してください")
    return f"{days:.1f}" + UNIT
