# 判断: 室温の入力は整数か小数を受け付ける。表示は「120 分」の形（整数の分）。試験を固定するため、入力はすべて引数で受け取る。
# パン生地の発酵時間を求める（U5402）。室温（摂氏）から発酵の時間（分）を求める。
# 外部への通信・ファイルの読み書き・現在日時の取得は行わない。
# {"責務":{"module":"室温から発酵の時間（分）を求める"},
#  "処理":["_is_number: 値が数値（真偽値と非有限値を除く）か確かめる","dough_rise_minutes: 室温の範囲を確かめ、式で時間を求めて整数の分に四捨五入する"],
#  "補足":"式は 時間 = 60 × 2^((25 − 室温) ÷ 10)。室温は 5〜40 度。25 度で 60 分になる。"}
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_is_number":"値が整数か小数の数値で、真偽値や無限大・NaN ではないかを判定する"},
#  "引数":{"value":"判定する値"},
#  "戻り値":{"判定結果":"数値なら True、それ以外は False"}}
def _is_number(value):
    # 真偽値は整数の一種として扱われるため、数値の入力としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    # 無限大や NaN は計算できないので拒否する
    return math.isfinite(value)


# {"責務":{"dough_rise_minutes":"室温から発酵の時間（分）を求め、表示の形を添えて返す"},
#  "処理":["室温が 5〜40 度の数値か確かめる","式 60 × 2^((25 − 室温) ÷ 10) で時間を求める","整数の分に四捨五入する","値と表示の文字列を辞書にして返す"],
#  "引数":{"room_celsius":"室温（摂氏）、5〜40"},
#  "戻り値":{"値":"発酵の時間（分）の int","表示":"「120 分」の形の文字列"},
#  "エラー":"室温が数値でない、または範囲外の時は ValueError",
#  "補足":["四捨五入は ROUND_HALF_UP（0.5 は切り上げ）","指数の計算は float で行い、四捨五入の直前に Decimal にする"]}
def dough_rise_minutes(room_celsius):
    # 範囲外や型の違う入力は、推測せずに拒否する
    if not _is_number(room_celsius) or not (5 <= room_celsius <= 40):
        raise ValueError("室温は 5〜40 度の数値で指定してください")

    # 式 60 × 2^((25 − 室温) ÷ 10) で発酵の時間（分）を求める
    minutes = 60 * 2 ** ((25 - room_celsius) / 10)
    # 整数の分に四捨五入する
    value = int(Decimal(str(minutes)).quantize(Decimal(1), rounding=ROUND_HALF_UP))

    return {"値": value, "表示": f"{value} 分"}
