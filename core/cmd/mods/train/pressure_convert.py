# 空気圧の値を kPa・psi・bar の間で換算する（U4623）。値と元の単位・換算先の単位を引数で受け取り、換算した値を返す。
# 外部への通信・保存は行わない。換算に使う係数は下の表に固定し、表にない単位は拒否する。
# {"責務":{"module":"空気圧を一度 kPa に直し、換算先の単位へ直す"},
#  "処理":["_check_value: 値が有限の数か確かめる","_check_unit: 単位が表にあるか確かめる","convert_pressure: kPa に直してから換算先の単位へ直す"],
#  "補足":"1 psi は約 6.894757293168 kPa、1 bar は 100 kPa として換算する。係数は表で固定する。"}

# 単位ごとの 1 単位あたりの kPa（表にない単位は受け付けない）
_KPA_PER_UNIT = {
    "kPa": 1.0,
    "psi": 6.894757293168,
    "bar": 100.0,
}


# {"責務":{"_check_value":"空気圧の値が数値で、有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","NaN と無限大を拒否する"],
#  "引数":{"value":"空気圧の値"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_value(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("空気圧の値は数値で指定してください")
    # NaN は自分自身と等しくないことを使って拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("空気圧の値は有限の数にしてください")
    return value


# {"責務":{"_check_unit":"単位が表（kPa・psi・bar）にあるか確かめ、不正なら拒否する"},
#  "処理":["文字列か確かめる","表のキーにあるか確かめる"],
#  "引数":{"unit":"単位の文字列","name":"エラー文に出す項目名"},
#  "戻り値":{"unit":"確かめた単位（そのまま返す）"},
#  "エラー":"文字列でない、または表にない単位の時は ValueError"}
def _check_unit(unit, name):
    if not isinstance(unit, str) or unit not in _KPA_PER_UNIT:
        raise ValueError(name + "は kPa・psi・bar のいずれかにしてください")
    return unit


# {"責務":{"convert_pressure":"空気圧の値を元の単位から換算先の単位へ換算して返す"},
#  "処理":["値と単位を確かめる","元の単位の値を kPa に直す","kPa を換算先の単位で割る"],
#  "引数":{"value":"空気圧の値（有限の数）","from_unit":"元の単位（kPa・psi・bar）","to_unit":"換算先の単位（kPa・psi・bar）"},
#  "戻り値":"換算した値（丸めない浮動小数）",
#  "エラー":"値が数値でない・有限でない、または単位が表にない時は ValueError"}
def convert_pressure(value, from_unit, to_unit):
    _check_value(value)
    _check_unit(from_unit, "元の単位")
    _check_unit(to_unit, "換算先の単位")

    # いったん kPa に直してから換算先の単位へ直す
    kpa = value * _KPA_PER_UNIT[from_unit]
    return kpa / _KPA_PER_UNIT[to_unit]
