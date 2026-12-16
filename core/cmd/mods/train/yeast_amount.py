# パン種の量（U4719）。小麦粉の重さと発酵の時間からパン種の量を求める純粋関数のモジュール。
# 外部への通信・ファイル書き込み・GPU は使わない。
# 判断（設計書に無い値）: 基準は小麦粉の 1 パーセント（60 分発酵）とし、発酵時間に反比例させる。
#   発酵の時間は 30 分以上 240 分以下に限り、それ以外は拒否する。結果は 0.1 グラム単位に丸める。
# {"責務":{"module":"小麦粉の重さと発酵の時間からパン種の量を割合で求める"},
#  "処理":["_check_minutes: 発酵の時間が範囲内の数値かを確かめる","yeast_grams: 小麦粉 × 1 パーセント × 60 ÷ 発酵の時間 を求め、0.1 グラム単位に丸める"],
#  "補足":"発酵が長いほど少ない量で済む。割合は設計の基準値であり、製品ごとの表示とは異なる場合がある。"}
import math

# 発酵時間の下限と上限（分）
_MIN_MINUTES = 30
_MAX_MINUTES = 240

# 基準の発酵時間（分）と、その時の小麦粉に対する割合
_BASE_MINUTES = 60
_BASE_RATIO = 0.01


# {"責務":{"_check_minutes":"発酵の時間が 30 分以上 240 分以下の数値かを確かめ、違えば拒否する"},
#  "処理":["bool を除外し、int か float かを確かめる","nan・無限大・範囲外を拒否する"],
#  "引数":{"minutes":"発酵の時間（分）"},
#  "戻り値":{"なし":"値が正しければ何もしない"},
#  "エラー":"数値でない、有限でない、または範囲外の時は ValueError"}
def _check_minutes(minutes):
    # bool は int の一種だが、時間としては意味がないので拒否する
    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)):
        raise ValueError("発酵の時間は数値で指定してください")
    if not math.isfinite(minutes) or not (_MIN_MINUTES <= minutes <= _MAX_MINUTES):
        raise ValueError("発酵の時間は 30 分以上 240 分以下にしてください")


# {"責務":{"yeast_grams":"小麦粉の重さと発酵の時間から、パン種の量（グラム）を割合で求める"},
#  "処理":["小麦粉の重さが 0 より大きい有限の数値か確かめる","発酵の時間が範囲内か確かめる","小麦粉 × 基準割合 × 基準時間 ÷ 発酵の時間 を求める","0.1 グラム単位に丸める"],
#  "引数":{"flour_g":"小麦粉の重さ（グラム）","ferment_minutes":"発酵の時間（分、30 以上 240 以下）"},
#  "戻り値":{"パン種":"パン種の量（グラム、小数第一位まで）"},
#  "エラー":"小麦粉の重さや発酵の時間が不正な時は ValueError"}
def yeast_grams(flour_g, ferment_minutes):
    if isinstance(flour_g, bool) or not isinstance(flour_g, (int, float)):
        raise ValueError("小麦粉の重さは数値で指定してください")
    if not math.isfinite(flour_g) or flour_g <= 0:
        raise ValueError("小麦粉の重さは 0 より大きい値にしてください")
    _check_minutes(ferment_minutes)

    # 発酵時間に反比例させ、基準時間より長ければ量を減らす
    grams = flour_g * _BASE_RATIO * _BASE_MINUTES / ferment_minutes
    return round(grams, 1)
