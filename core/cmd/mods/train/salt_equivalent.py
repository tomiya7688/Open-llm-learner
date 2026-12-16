# 食塩相当量を求める（U4614）。醤油などの量と食塩の割合を引数で受け取り、食塩相当量（g、小数第一位）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"調味料の量と食塩の割合から食塩相当量を求める"},
#  "処理":["_non_negative_number: 0 以上の数値か確かめる","_percent: 0 から 100 の割合か確かめる","salt_equiv_g: 量に割合を掛け、百で割って小数第一位に丸める"],
#  "補足":"量は ml で受け取り、比重は 1 として g の値とみなす。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_non_negative_number":"値が 0 以上の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","負の値なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラーメッセージに出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または負の時は ValueError"}
def _non_negative_number(value, name):
    # bool は int の一種なので、数量として誤って通さないために先に除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if value < 0:
        raise ValueError(f"{name}は 0 以上で指定してください")
    return value


# {"責務":{"_percent":"割合が 0 から 100 の範囲の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","0 未満または 100 を超える時は拒否する"],
#  "引数":{"value":"確かめる割合（%）"},
#  "戻り値":{"value":"確かめた割合（そのまま返す）"},
#  "エラー":"数値でない、または 0 から 100 の外の時は ValueError"}
def _percent(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("食塩の割合は数値で指定してください")
    if value < 0 or value > 100:
        raise ValueError("食塩の割合は 0 から 100 の間で指定してください")
    return value


# {"責務":{"salt_equiv_g":"量と食塩の割合から食塩相当量（g）を求める"},
#  "処理":["量と割合を検査する","量に割合を掛け、百で割る","小数第一位に四捨五入する"],
#  "引数":{"sauce_ml":"醤油などの量（ml、0 以上）","salt_pct":"食塩の割合（%、0 から 100）"},
#  "戻り値":{"salt_g":"食塩相当量（g、小数第一位）"},
#  "エラー":"量が数値でない・負、または割合が 0 から 100 の外の時は ValueError"}
def salt_equiv_g(sauce_ml, salt_pct):
    sauce_ml = _non_negative_number(sauce_ml, "量")
    salt_pct = _percent(salt_pct)

    # 量に割合を掛けて百で割り、食塩の量を求める
    salt = Decimal(str(sauce_ml)) * Decimal(str(salt_pct)) / Decimal(100)

    # 小数第一位に四捨五入して返す
    return float(salt.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
