# 判断: 表示は「200.0 g」の形（小数第一位まで）。梅の重さの入力は整数か小数を受け付ける。試験を固定するため、入力はすべて引数で受け取る。
# 梅干しの塩の量を求める（U5404）。梅の重さ（グラム）から塩の量（グラム）を求める。
# 外部への通信・ファイルの読み書き・現在日時の取得は行わない。
# {"責務":{"module":"梅の重さから梅干しの塩の量（グラム）を求める"},
#  "処理":["_is_number: 値が数値（真偽値と非有限値を除く）か確かめる","ume_salt_grams: 梅の重さの範囲を確かめ、式で塩の量を求めて小数第一位に四捨五入する"],
#  "補足":"式は 塩 = 梅の重さ × 0.2。梅の重さは 100〜10000 グラム。"}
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


# {"責務":{"ume_salt_grams":"梅の重さから塩の量（グラム）を求め、表示の形を添えて返す"},
#  "処理":["梅の重さが 100〜10000 グラムの数値か確かめる","Decimal で 梅の重さ × 0.2 を求める","小数第一位に四捨五入する","値と表示の文字列を辞書にして返す"],
#  "引数":{"ume_grams":"梅の重さ（グラム）、100〜10000"},
#  "戻り値":{"値":"塩の量（グラム、小数第一位まで）の float","表示":"「200.0 g」の形の文字列"},
#  "エラー":"梅の重さが数値でない、または範囲外の時は ValueError",
#  "補足":["二進小数の誤差を避けるため、文字列から Decimal を作って計算する","四捨五入は ROUND_HALF_UP（0.5 は切り上げ）"]}
def ume_salt_grams(ume_grams):
    # 範囲外や型の違う入力は、推測せずに拒否する
    if not _is_number(ume_grams) or not (100 <= ume_grams <= 10000):
        raise ValueError("梅の重さは 100〜10000 グラムの数値で指定してください")

    # 梅の重さ × 0.2 で塩の量（グラム）を求める
    salt = Decimal(str(ume_grams)) * Decimal("0.2")
    # 小数第一位に四捨五入して float にする
    value = float(salt.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

    return {"値": value, "表示": f"{value:.1f} g"}
