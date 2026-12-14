# 星の等級と明るさの比の換算（U2406）。等級差と明るさの比を相互に換算する。
# 等級は見かけの等級の数値のみを扱い、大気や距離の補正は行わない。標準ライブラリ（math・numbers）だけを使う。
# {"責務":{"module":"星の等級と明るさの比を相互に換算する"},
#  "処理":["_check_finite_real: 有限の実数であることを検査する","_check_positive_ratio: 比が 0 より大きい有限の数であることを検査する","brightness_ratio: 二つの等級から明るさの比を求める","magnitude_diff: 比から等級差を求める","flux_ratio_from_mags: 二つの等級から明るさの比を求める（brightness_ratio と同じ）"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math
import numbers

# 等級から比への換算の係数（等級差 1 は明るさ比 10^0.4）
_MAG_FACTOR = 0.4

# 比から等級差への換算の係数（等級差 = −2.5 × log10(比)）
_LOG_FACTOR = 2.5


# {"責務":{"_check_finite_real":"有限の実数（bool を除く）であることを検査する"},
#  "処理":["bool は数として扱わない","numbers.Real でない値を拒否する","inf・nan を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"検査を通った値を float にして返す",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _check_finite_real(value, name):
    # bool は int の一種だが、等級や比としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError(f"{name} は数で指定してください")
    x = float(value)
    # inf・nan は換算に使えないので拒否する
    if not math.isfinite(x):
        raise ValueError(f"{name} は有限の数で指定してください")
    return x


# {"責務":{"_check_positive_ratio":"0 より大きい有限の比であることを検査する"},
#  "処理":["_check_finite_real で数として検査する","0 以下の比を拒否する"],
#  "引数":{"ratio":"検査する明るさの比","name":"エラー文に出す項目名"},
#  "戻り値":"検査を通った比を float にして返す",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"数でない・bool・有限でない・0 以下の場合"}}
def _check_positive_ratio(ratio, name):
    x = _check_finite_real(ratio, name)
    # 比が 0 以下だと log10 が定義できないので拒否する
    if x <= 0:
        raise ValueError(f"{name} は 0 より大きい数で指定してください")
    return x


# {"責務":{"brightness_ratio":"二つの見かけの等級から明るさの比（明るい側 ÷ 暗い側）を求める"},
#  "処理":["両方の等級を有限の数として検査する","等級の差 m2 − m1 に対し 10^(0.4 × (m2 − m1)) を求める","結果が有限でない場合は拒否する"],
#  "引数":{"mag_bright":"明るい側の見かけの等級（数値）","mag_dim":"暗い側の見かけの等級（数値）"},
#  "戻り値":"明るい側 ÷ 暗い側の明るさの比（float、0 より大きい）",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"等級が数でない・bool・有限でない場合、または結果が有限の範囲を超える場合"}}
def brightness_ratio(mag_bright, mag_dim):
    m1 = _check_finite_real(mag_bright, "mag_bright")
    m2 = _check_finite_real(mag_dim, "mag_dim")
    try:
        result = math.pow(10.0, _MAG_FACTOR * (m2 - m1))
    except OverflowError:
        raise ValueError("等級の差が大きすぎて明るさの比を求められません") from None
    # 差が極端な時は結果が inf になるので拒否する
    if not math.isfinite(result) or result <= 0:
        raise ValueError("等級の差が大きすぎて明るさの比を求められません")
    return result


# {"責務":{"magnitude_diff":"明るさの比から等級差（−2.5 × log10(比)）を求める"},
#  "処理":["比を 0 より大きい有限の数として検査する","−2.5 × log10(比) を求める"],
#  "引数":{"ratio":"明るさの比（0 より大きい有限の数）"},
#  "戻り値":"等級差（float）。比が 1 より大きいと負の値になる（brightness_ratio の m1 − m2 に当たる）",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"比が数でない・bool・有限でない・0 以下の場合"}}
def magnitude_diff(ratio):
    x = _check_positive_ratio(ratio, "ratio")
    return -_LOG_FACTOR * math.log10(x)


# {"責務":{"flux_ratio_from_mags":"二つの見かけの等級から明るさの比を求める（brightness_ratio と同じ換算）"},
#  "処理":["brightness_ratio に同じ引数順で委譲する"],
#  "引数":{"m1":"一方の天体の見かけの等級（明るい側として扱う）","m2":"もう一方の天体の見かけの等級（暗い側として扱う）"},
#  "戻り値":"m1 側の明るさ ÷ m2 側の明るさ（float、0 より大きい）",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"brightness_ratio と同じ条件"}}
def flux_ratio_from_mags(m1, m2):
    return brightness_ratio(m1, m2)
