# ジョギングの一キロメートルあたりのペースを求める（U5409）。時間と距離から、分と秒で表す。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 結果は {"総秒数": 整数, "分": 整数, "秒": 0〜59 の整数, "表示": "5分30秒/km"} の辞書で返す。
# 判断: 時間と距離は整数または小数を受け付け、真偽値は拒否する。秒の表示は二桁（例: 05）にする。
# {"責務":{"module":"時間と距離から一キロメートルあたりのペースを分と秒で求める"},
#  "処理":["_require_number: 数値の型と範囲を確かめる","pace_min_per_km: 総秒数を四捨五入で求め、分と秒に分けて表示する"],
#  "補足":"総秒数は Decimal で求め、四捨五入（ROUND_HALF_UP）にする。"}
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


# {"責務":{"pace_min_per_km":"時間と距離から、一キロメートルあたりのペースを分と秒で求める"},
#  "処理":["時間は 1〜1440 分、距離は 0.1〜100 キロメートルか確かめる","総秒数 = 時間 × 60 ÷ 距離 を四捨五入する","総秒数を分と秒に分け、表示の文字列を作る"],
#  "引数":{"minutes":"時間（分）、1〜1440","km":"距離（キロメートル）、0.1〜100"},
#  "戻り値":{"総秒数":"一キロメートルあたりの秒数の整数","分":"分の整数","秒":"秒の整数（0〜59）","表示":"ペースの文字列（例: 5分30秒/km）"},
#  "エラー":"範囲の外、または数値でない時は ValueError"}
def pace_min_per_km(minutes, km):
    minutes = _require_number("時間", minutes, 1, 1440)
    km = _require_number("距離", km, 0.1, 100)

    # 文字列から Decimal にして割り、総秒数を四捨五入する
    total = (Decimal(str(minutes)) * 60 / Decimal(str(km))).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    total_seconds = int(total)
    pace_minutes, pace_seconds = divmod(total_seconds, 60)

    return {
        "総秒数": total_seconds,
        "分": pace_minutes,
        "秒": pace_seconds,
        "表示": f"{pace_minutes}分{pace_seconds:02d}秒/km",
    }
