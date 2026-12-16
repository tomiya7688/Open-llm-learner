# プールに加える塩素の量を出す（U5010）。水量、現在の濃度、目標の濃度を引数で受け取り、加える塩素の量（グラム）を辞書で返す。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"水量と濃度の差から加える塩素の量を求める"},
#  "処理":["_check_real: 数値で有限か確かめる","pool_chlorine_dose: 水量に濃度の差を掛けて塩素の量を求める"],
#  "補足":"判断: 濃度は ppm（1 立方メートルあたりのグラム数。mg/L と同じ値）で受け取り、水量は立方メートルとする。この単位なら換算は不要で、塩素の量（グラム）は水量（立方メートル）と濃度の差（ppm）の積になる。目標が現在より低い時は加える量を 0 グラムとする。結果は小数第一位に四捨五入する。"}
from decimal import Decimal, ROUND_HALF_UP


# {"責務":{"_check_real":"値が bool を除く数値で有限かを確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","nan と無限大を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値（そのまま返す）"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_real(value, name):
    # bool は数値として扱わない（True を 1 と誤認しないため）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + "は数値で指定してください")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(name + "は有限の数にしてください")
    return value


# {"責務":{"pool_chlorine_dose":"水量と現在・目標の濃度から加える塩素の量（グラム）を求めて返す"},
#  "処理":["水量が 0 より大きく、濃度が 0 以上か確かめる","目標と現在の差を求め、負なら 0 とする","水量（立方メートル）に差（ppm）を掛けて塩素の量（グラム）を求め、小数第一位に丸める"],
#  "引数":{"water_m3":"プールの水量（立方メートル、0 より大きい）","current_ppm":"現在の濃度（ppm、0 以上）","target_ppm":"目標の濃度（ppm、0 以上）"},
#  "戻り値":{"塩素の量":"加える塩素の量（グラム、小数第一位、0 以上）"},
#  "エラー":"水量が 0 以下、濃度が負、または数値でない時は ValueError"}
def pool_chlorine_dose(water_m3, current_ppm, target_ppm):
    _check_real(water_m3, "水量")
    _check_real(current_ppm, "現在の濃度")
    _check_real(target_ppm, "目標の濃度")
    if water_m3 <= 0:
        raise ValueError("水量は 0 より大きい数にしてください")
    if current_ppm < 0 or target_ppm < 0:
        raise ValueError("濃度は 0 以上の数にしてください")

    # 目標が現在以下なら塩素は加えない
    difference = max(target_ppm - current_ppm, 0)

    # 水量（立方メートル）に濃度の差（ppm = g/m3）を掛けて、グラムの量を求める
    grams = water_m3 * difference

    # 表示用に小数第一位で四捨五入する（Decimal で浮動小数の誤差を避ける）
    rounded = Decimal(repr(grams)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)

    return {"塩素の量": float(rounded)}
