# 判断: 表示は「3.00 倍」の形（小数第二位まで、酢を 1 としたときの倍率）。油と酢の入力は整数か小数を受け付ける。試験を固定するため、入力はすべて引数で受け取る。
# ドレッシングの油と酢の比を求める（U5405）。油と酢の量（ミリリットル）から、酢を 1 としたときの油の比を求める。
# 外部への通信・ファイルの読み書き・現在日時の取得は行わない。
# {"責務":{"module":"油と酢の量から油と酢の比を求める"},
#  "処理":["_is_number: 値が数値（真偽値と非有限値を除く）か確かめる","dressing_oil_vinegar_ratio: 油と酢の範囲を確かめ、油 ÷ 酢を小数第二位に四捨五入する"],
#  "補足":"式は 比 = 油 ÷ 酢。油と酢は 1〜1000 ミリリットル。"}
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


# {"責務":{"dressing_oil_vinegar_ratio":"油と酢の量から油と酢の比を求め、表示の形を添えて返す"},
#  "処理":["油と酢がそれぞれ 1〜1000 ミリリットルの数値か確かめる","Decimal で 油 ÷ 酢 を求める","小数第二位に四捨五入する","値と表示の文字列を辞書にして返す"],
#  "引数":{"oil_ml":"油の量（ミリリットル）、1〜1000","vinegar_ml":"酢の量（ミリリットル）、1〜1000"},
#  "戻り値":{"値":"油と酢の比（酢を 1 としたとき、小数第二位まで）の float","表示":"「3.00 倍」の形の文字列"},
#  "エラー":"油または酢が数値でない、または範囲外の時は ValueError",
#  "補足":["二進小数の誤差を避けるため、文字列から Decimal を作って計算する","四捨五入は ROUND_HALF_UP（0.5 は切り上げ）"]}
def dressing_oil_vinegar_ratio(oil_ml, vinegar_ml):
    # 範囲外や型の違う入力は、推測せずに拒否する
    if not _is_number(oil_ml) or not (1 <= oil_ml <= 1000):
        raise ValueError("油は 1〜1000 ミリリットルの数値で指定してください")
    if not _is_number(vinegar_ml) or not (1 <= vinegar_ml <= 1000):
        raise ValueError("酢は 1〜1000 ミリリットルの数値で指定してください")

    # 油 ÷ 酢 で比を求める
    ratio = Decimal(str(oil_ml)) / Decimal(str(vinegar_ml))
    # 小数第二位に四捨五入して float にする
    value = float(ratio.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    return {"値": value, "表示": f"{value:.2f} 倍"}
