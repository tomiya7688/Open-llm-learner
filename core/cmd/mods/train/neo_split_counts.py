# 判断: 学習件数は『四捨五入』として半分を切り上げる（Python の round の偶数丸めは使わない）。比率は repr の十進表記で計算し、二進の誤差で丸めが変わらないようにする。学習が 0 件になるのは許す
# 全件数と学習の比率から、学習件数と検証件数を求める純粋関数の試験対象。外部への通信・ファイル操作は行わない。
# {"責務":{"module":"全件数と学習比率から学習件数と検証件数を求める"},
#  "処理":["件数と比率の型を確かめる","比率が 0 より大きく 1 未満の有限の数か確かめる","学習件数を四捨五入（半分は切り上げ）で求める","検証件数を全件数から引く"],
#  "補足":"学習件数と検証件数の合計は必ず全件数に一致する。"}
import decimal
import math


# {"責務":{"split_counts":"全件数と学習比率から（学習件数, 検証件数）を求める"},
#  "処理":["全件数が int（bool を除く）で 0 以上か確かめる","比率が int か float（bool を除く）か確かめる","比率が 0 より大きく 1 未満の有限の数か確かめる","学習件数を全件数×比率の四捨五入（半分は切り上げ）で求める","検証件数を全件数から学習件数を引いて求める"],
#  "引数":{"total":"全件数（int、0 以上）","train_ratio":"学習の比率（0 より大きく 1 未満の有限の数）"},
#  "戻り値":{"tuple":"(学習件数, 検証件数) の二つの int"},
#  "エラー":"全件数が負、または比率が範囲外・有限でない時は ValueError。型が違う時（bool を含む）は TypeError"}
def split_counts(total: int, train_ratio: float) -> tuple:
    # 全件数の型と範囲を確かめる（bool は数値として扱わない）
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    if total < 0:
        raise ValueError("total は 0 以上で指定してください")
    # 比率の型を確かめる（bool は数値として扱わない）
    if isinstance(train_ratio, bool) or not isinstance(train_ratio, (int, float)):
        raise TypeError("train_ratio は数値で指定してください")
    ratio = float(train_ratio)
    # NaN や無限大は範囲の比較では防げないので、先に有限かどうかを確かめる
    if not math.isfinite(ratio) or not (0.0 < ratio < 1.0):
        raise ValueError("train_ratio は 0 より大きく 1 未満の有限の数にしてください")
    # 比率を repr の十進表記で扱い、二進の誤差で半分の丸めが変わらないようにする
    exact = decimal.Decimal(repr(ratio)) * total
    train = int(exact.to_integral_value(rounding=decimal.ROUND_HALF_UP))
    # 残りをすべて検証に回す
    return train, total - train
