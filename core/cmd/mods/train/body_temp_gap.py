# 体温と平熱の差を求め、段階を分ける（U4604）。体温と平熱（℃）を引数で受け取り、差（小数第一位、符号付き）と段階を辞書で返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"体温と平熱の差を符号付きで求め、平熱の範囲内・微熱・高熱の段階に分ける"},
#  "処理":["_check_number: 数値で有限か確かめる","_check_body_temp: 体温が 30 以上 45 以下か確かめる","temp_gap_from_normal: 差を小数第一位に丸め、段階を決める"],
#  "補足":"段階の閾値（0.5 度、38.0 度）は設計書に値の指定が無いため、この先頭の定数として置いた。値は要確認。"}
from decimal import Decimal, ROUND_HALF_UP

# 平熱からの上昇がこの値未満なら「平熱の範囲内」とする（設計書に値の指定なし。要確認）
_NORMAL_RANGE_LIMIT = Decimal("0.5")
# 体温がこの値以上なら「高熱」とする（設計書に値の指定なし。要確認）
_HIGH_FEVER_LIMIT = Decimal("38.0")
# 体温として受け付ける下限と上限（設計書の指定）
_BODY_TEMP_MIN = Decimal("30")
_BODY_TEMP_MAX = Decimal("45")


# {"責務":{"_check_number":"値が数値で有限であることを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_number(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数で指定してください")
    return value


# {"責務":{"_check_body_temp":"体温が 30 以上 45 以下の数値であることを確かめ、外なら拒否する"},
#  "処理":["_check_number で数値として確かめる","30 未満または 45 を超える時は拒否する"],
#  "引数":{"body_temp":"確かめる体温（℃）"},
#  "戻り値":{"body_temp":"確かめた体温（そのまま返す）"},
#  "エラー":"数値でない、有限でない、または 30 から 45 の外の時は ValueError"}
def _check_body_temp(body_temp):
    _check_number(body_temp, "体温")
    if not (_BODY_TEMP_MIN <= Decimal(repr(body_temp)) <= _BODY_TEMP_MAX):
        raise ValueError("体温は 30 以上 45 以下で指定してください")
    return body_temp


# {"責務":{"temp_gap_from_normal":"体温と平熱の差を符号付きで求め、段階を付けて返す"},
#  "処理":["体温を 30 から 45 の範囲で確かめる","平熱を有限の数として確かめる","体温から平熱を引き、小数第一位に四捨五入する","平熱からの上昇が閾値未満なら平熱の範囲内、体温が閾値以上なら高熱、それ以外は微熱とする"],
#  "引数":{"body_temp":"体温（℃、30 から 45）","normal_temp":"平熱（℃、有限の数）"},
#  "戻り値":{"差":"体温から平熱を引いた差（℃、小数第一位、符号付き）","段階":"平熱の範囲内・微熱・高熱のいずれか"},
#  "エラー":"体温が 30 から 45 の外、または数値でない・有限でない時は ValueError"}
def temp_gap_from_normal(body_temp, normal_temp):
    _check_body_temp(body_temp)
    _check_number(normal_temp, "平熱")

    # 浮動小数の誤差を避けるため、文字列経由で Decimal にして差を求める
    body = Decimal(repr(body_temp))
    normal = Decimal(repr(normal_temp))
    gap = (body - normal).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    # 段階は、表示と同じ丸めた差と体温で決める
    if gap < _NORMAL_RANGE_LIMIT:
        stage = "平熱の範囲内"
    elif body >= _HIGH_FEVER_LIMIT:
        stage = "高熱"
    else:
        stage = "微熱"

    return {"差": float(gap), "段階": stage}
