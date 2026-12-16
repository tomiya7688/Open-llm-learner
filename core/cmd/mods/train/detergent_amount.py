# 洗剤の量を求める（U4613）。水の量と濃度を引数で受け取り、洗剤の量（ml）を返す。
# 外部への通信・保存は行わない。濃度の既定値は持たず、呼び出し側が必ず渡す。
# {"責務":{"module":"水の量と濃度から洗剤の量を求める"},
#  "処理":["_non_negative_number: 0 以上の数値か確かめる","detergent_ml: 水の量に濃度を掛ける"],
#  "補足":"水の量は L、濃度は ml/L で受け取り、結果は ml で返す。"}
from decimal import Decimal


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


# {"責務":{"detergent_ml":"水の量と濃度から洗剤の量（ml）を求める"},
#  "処理":["水の量と濃度を検査する","水の量（L）に濃度（ml/L）を掛ける"],
#  "引数":{"water_l":"水の量（L、0 以上）","conc_ml_per_l":"濃度（ml/L、0 以上、呼び出し側が指定）"},
#  "戻り値":{"ml":"洗剤の量（ml）"},
#  "エラー":"いずれかの値が数値でない、または負の時は ValueError"}
def detergent_ml(water_l, conc_ml_per_l):
    water_l = _non_negative_number(water_l, "水の量")
    conc_ml_per_l = _non_negative_number(conc_ml_per_l, "濃度")

    # 小数の誤差を避けるため、10 進数のまま掛けて float に戻す
    result = Decimal(str(water_l)) * Decimal(str(conc_ml_per_l))
    return float(result)
