# 旅程の移動距離を合計する（U4419）。区間の距離（km）の一覧から、合計の距離を求める。
# 負の距離と数でない値は ValueError にする。区間が無い時は 0 を返す。標準ライブラリだけを使う。
# {"責務":{"module":"区間の距離の合計を求める"},
#  "処理":["_to_km: 0 以上の有限な数か検査する","total_distance: 各区間を検査し、合計を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math


# {"責務":{"_to_km":"0 以上の有限な距離（km）か検査する"},
#  "処理":["bool を除外する","数でなければ ValueError にする","有限でない値や負の値を ValueError にする"],
#  "引数":{"value":"検査する距離（km）"},
#  "戻り値":{"float":"検査済みの距離"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"数でない時、有限でない時、負の時"}}
def _to_km(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("区間の距離は数で指定してください")
    if not math.isfinite(value):
        raise ValueError("区間の距離は有限な数で指定してください")
    if value < 0:
        raise ValueError("区間の距離は 0 以上にしてください")
    return float(value)


# {"責務":{"total_distance":"区間の距離の合計を求める"},
#  "処理":["一覧が list か tuple か検査する","各区間を検査する","誤差を抑えて合計する（区間が無い時は 0.0）"],
#  "引数":{"legs":"区間の距離（km）の一覧"},
#  "戻り値":{"float":"合計の距離（km）"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"一覧の形が不正な時、区間の距離が不正な時"}}
def total_distance(legs):
    if not isinstance(legs, (list, tuple)):
        raise ValueError("区間の一覧は list か tuple で指定してください")
    checked = [_to_km(leg) for leg in legs]
    # math.fsum は浮動小数の誤差を抑えて合計する
    return math.fsum(checked)
