# 瓶の大きさと本数から蜂蜜の総量（キログラム）を求める（U4702）。外部への通信・保存は行わない。
# {"責務":{"module":"瓶の中身の重さと本数から蜂蜜の総量をキログラムで求める純粋関数を提供する"},
#  "処理":["瓶の中身の重さ（グラム）を正の数として確かめる","本数を 1 以上の整数として確かめる","積をキログラムに直し、小数第二位に四捨五入する"],
#  "補足":"判断（設計書に値が無いため仮に決めた）: 瓶の大きさは「中身の正味重量（グラム）」として受け取る。体積（ミリリットル）ではなく重さで換算するため、比重の仮定を置かない。丸めは ROUND_HALF_UP。"}
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_positive":"値が数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(name + "は 0 より大きい有限の数にしてください")
    return value


# {"責務":{"honey_stock_kg":"瓶の中身の重さと本数から蜂蜜の総量をキログラムで求める"},
#  "処理":["中身の重さを正の数として確かめる","本数を 1 以上の整数として確かめる","重さと本数の積をグラムからキログラムに直す","小数第二位に四捨五入する"],
#  "引数":{"jar_g":"瓶一本の中身の正味重量（グラム、正の数）","count":"瓶の本数（1 以上の整数）"},
#  "戻り値":{"kg":"蜂蜜の総量（キログラム、小数第二位の数値）"},
#  "エラー":"重さが 0 以下・数値でない・有限でない、または本数が 1 未満・整数でない時は ValueError"}
def honey_stock_kg(jar_g, count):
    _check_positive(jar_g, "瓶の中身の重さ")

    # 本数は bool を除く整数だけを受け付ける（0.5 本のような値を通さない）
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("本数は 1 以上の整数で指定してください")

    # グラムの積をキログラムに直す（浮動小数の誤差を避けるため Decimal を使う）
    total_kg = Decimal(repr(jar_g)) * count / Decimal("1000")

    # 表示用に小数第二位へ四捨五入する
    rounded = total_kg.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(rounded)
