# 換気回数を求める（U4615）。部屋の容積と一時間あたりの換気量を引数で受け取り、換気回数（回/時、小数第一位）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"部屋の容積と換気量から換気回数を求める"},
#  "処理":["_positive_number: 正の数値か確かめる","_non_negative_number: 0 以上の数値か確かめる","air_changes_per_hour: 換気量を容積で割り、小数第一位に丸める"],
#  "補足":"換気回数は一時間に部屋の空気が入れ替わる回数で、単位は回/時とする。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_positive_number":"値が正の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","0 以下なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラーメッセージに出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または 0 以下の時は ValueError"}
def _positive_number(value, name):
    # bool は int の一種なので、数量として誤って通さないために先に除く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if value <= 0:
        raise ValueError(f"{name}は 0 より大きい値で指定してください")
    return value


# {"責務":{"_non_negative_number":"値が 0 以上の数値（bool を除く）か確かめる"},
#  "処理":["bool は数値として扱わず拒否する","int または float でなければ拒否する","負の値なら拒否する"],
#  "引数":{"value":"確かめる値","name":"エラーメッセージに出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または負の時は ValueError"}
def _non_negative_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if value < 0:
        raise ValueError(f"{name}は 0 以上で指定してください")
    return value


# {"責務":{"air_changes_per_hour":"容積と換気量から換気回数（回/時）を求める"},
#  "処理":["容積（正）と換気量（0 以上）を検査する","換気量を容積で割る","小数第一位に四捨五入する"],
#  "引数":{"volume_m3":"部屋の容積（m³、0 より大きい）","vent_m3_per_h":"一時間あたりの換気量（m³、0 以上）"},
#  "戻り値":{"times_per_h":"換気回数（回/時、小数第一位）"},
#  "エラー":"容積が数値でない・0 以下、または換気量が数値でない・負の時は ValueError"}
def air_changes_per_hour(volume_m3, vent_m3_per_h):
    volume_m3 = _positive_number(volume_m3, "容積")
    vent_m3_per_h = _non_negative_number(vent_m3_per_h, "換気量")

    # 換気量を容積で割り、一時間に入れ替わる回数を求める
    rate = Decimal(str(vent_m3_per_h)) / Decimal(str(volume_m3))

    # 小数第一位に四捨五入して返す
    return float(rate.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
