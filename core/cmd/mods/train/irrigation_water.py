# 灌水量の見積もり（U4717）。畑の面積と植物の種類と天気から一回の水やりの量を求める純粋関数のモジュール。
# 外部への通信・ファイル書き込み・GPU は使わない。
# 判断（設計書に無い値）: 植物一平方メートルあたりの基本量（リットル）は 葉物 4.0、根菜 2.5、果菜 5.0 とする。
#   天気の係数は 晴れ 1.0、くもり 0.8、雨 0.5 とする（雨の日は量を減らす）。結果は 0.1 リットル単位に丸める。
# {"責務":{"module":"畑の面積と植物の種類と天気から一回の水やりの量を求める"},
#  "処理":["_check_positive_area: 面積が 0 より大きい有限の数値かを確かめる","irrigation_liters: 面積に植物の基本量と天気の係数を掛け、0.1 リットル単位に丸める"],
#  "補足":"植物の種類と天気は表にある名前だけを受け付ける。表に無い名前は推測せず拒否する。"}
import math

# 植物の種類ごとの一平方メートルあたりの基本量（リットル）
_LITERS_PER_M2 = {"葉物": 4.0, "根菜": 2.5, "果菜": 5.0}

# 天気ごとの係数（雨の日は量を減らす）
_WEATHER_FACTOR = {"晴れ": 1.0, "くもり": 0.8, "雨": 0.5}


# {"責務":{"_check_positive_area":"面積が 0 より大きい有限の数値かを確かめ、違えば拒否する"},
#  "処理":["bool を除外し、int か float かを確かめる","nan・無限大・0 以下を拒否する"],
#  "引数":{"area_m2":"畑の面積（平方メートル）"},
#  "戻り値":{"なし":"値が正しければ何もしない"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_positive_area(area_m2):
    # bool は int の一種だが、面積としては意味がないので拒否する
    if isinstance(area_m2, bool) or not isinstance(area_m2, (int, float)):
        raise ValueError("畑の面積は数値で指定してください")
    if not math.isfinite(area_m2) or area_m2 <= 0:
        raise ValueError("畑の面積は 0 より大きい値にしてください")


# {"責務":{"irrigation_liters":"畑の面積と植物の種類と天気から、一回の水やりの量（リットル）を求める"},
#  "処理":["面積が正しい数値か確かめる","植物の種類と天気が表にあるか確かめる","面積に植物の基本量と天気の係数を掛ける","0.1 リットル単位に丸める"],
#  "引数":{"area_m2":"畑の面積（平方メートル）","plant":"植物の種類（葉物・根菜・果菜）","weather":"天気（晴れ・くもり・雨）"},
#  "戻り値":{"リットル":"一回の水やりの量（リットル、小数第一位まで）"},
#  "エラー":"面積が数値でない・0 以下、または植物・天気が表に無い時は ValueError"}
def irrigation_liters(area_m2, plant, weather):
    _check_positive_area(area_m2)
    if plant not in _LITERS_PER_M2:
        raise ValueError("植物の種類は 葉物・根菜・果菜 のいずれかにしてください")
    if weather not in _WEATHER_FACTOR:
        raise ValueError("天気は 晴れ・くもり・雨 のいずれかにしてください")

    # 面積 × 基本量 × 天気の係数で量を出し、0.1 リットル単位に丸める
    liters = area_m2 * _LITERS_PER_M2[plant] * _WEATHER_FACTOR[weather]
    return round(liters, 1)
