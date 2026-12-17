# ゴルフのハンディキャップ指数を求める（U5410）。スコア・コースの評価値・スロープから指数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 結果は {"値": 小数第一位の数値, "表示": "12.3 指数"} の辞書で返す（スコアが評価値より小さい時は負の指数になる）。
# 判断: スコアとスロープは整数、評価値は整数または小数を受け付け、真偽値は拒否する。
# {"責務":{"module":"スコア・評価値・スロープからゴルフのハンディキャップ指数を求める"},
#  "処理":["_require_number: 数値の型と範囲を確かめる","golf_handicap_index: (スコア − 評価値) × 113 ÷ スロープを小数第一位に四捨五入する"],
#  "補足":"端数は四捨五入（ROUND_HALF_UP）。Decimal で計算し、浮動小数点の誤差を避ける。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_require_number":"数値（整数または小数）の型と範囲を確かめる"},
#  "処理":["真偽値や数値以外の型なら拒否する","範囲の外なら拒否する"],
#  "引数":{"name":"項目名（エラー文に使う）","value":"確かめる値","low":"下限（含む）","high":"上限（含む）"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"型が違う、または範囲外、NaN、無限大の時は ValueError"}
def _require_number(name, value, low, high):
    # True / False は数値として扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    # NaN や無限大は範囲の比較で外れるため、ここで拒否される
    if not low <= value <= high:
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")
    return value


# {"責務":{"golf_handicap_index":"スコアとコースの評価値・スロープから、ハンディキャップ指数を求める"},
#  "処理":["スコアは 40〜200、評価値は 50.0〜80.0、スロープは 55〜155 か確かめる","(スコア − 評価値) × 113 ÷ スロープを Decimal で求める","小数第一位に四捨五入し、表示の文字列を作る"],
#  "引数":{"score":"スコア、40〜200","rating":"コースの評価値、50.0〜80.0","slope":"スロープ、55〜155"},
#  "戻り値":{"値":"ハンディキャップ指数、小数第一位の数値","表示":"指数と単位の文字列（例: 12.3 指数）"},
#  "エラー":"範囲の外、または数値でない時は ValueError"}
def golf_handicap_index(score, rating, slope):
    score = _require_number("スコア", score, 40, 200)
    rating = _require_number("評価値", rating, 50.0, 80.0)
    slope = _require_number("スロープ", slope, 55, 155)

    # 文字列から Decimal にして、差・掛け算・割り算を誤差なく行う
    index = (Decimal(str(score)) - Decimal(str(rating))) * Decimal("113") / Decimal(str(slope))
    rounded = index.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    # 0 の時に「-0.0」と出さないよう、符号を外す
    if rounded == 0:
        rounded = abs(rounded)

    return {"値": float(rounded), "表示": f"{rounded:f} 指数"}
