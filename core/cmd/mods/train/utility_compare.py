#!/usr/bin/env python3
# 電気・ガス・水道の今月と前月の金額から、差と増減の割合（小数第一位）を返す純粋な関数。外部通信や保存はしない。
from decimal import Decimal, ROUND_HALF_UP


def _check_amount(value, label):
    # {"責務":{"_check_amount":"金額が 0 以上の整数か検証する"},"処理":["bool と整数以外を弾く","負の値を弾く"],"引数":{"value":"検証する金額","label":"エラー文に使う項目名"},"戻り値":{},"エラー":{"ValueError":"整数でない・負の値"},"副作用":{}}
    # bool は int の一種なので、金額としては先に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("%sは整数の円で指定してください: %r" % (label, value))
    # 検針の金額は負にならないので、負の値は入力の誤りとして弾く
    if value < 0:
        raise ValueError("%sは 0 以上で指定してください: %r" % (label, value))


# {"責務":{"compare_months":"今月と前月の金額から、差と増減の割合（小数第一位）を求める"},"処理":["両方の金額を検証する","前月が 0 円なら割合が決まらないので弾く","今月から前月を引いて差を求める","差を前月で割って百分率にし、小数第一位で四捨五入する"],"引数":{"this_month":"今月の金額（円・0 以上の整数）","last_month":"前月の金額（円・0 より大きい整数）"},"戻り値":{"difference":"今月から前月を引いた差（円・負なら減少）","percent":"前月に対する増減の割合（％・小数第一位の Decimal）"},"エラー":{"ValueError":"金額が整数でない・負・前月が 0 円"},"副作用":{},"補足":["割合は Decimal で計算し、四捨五入は ROUND_HALF_UP で行う","割合は前月を基準にした増減で、符号が増加と減少を表す"]}
def compare_months(this_month, last_month):
    # 今月と前月の金額を検証する
    _check_amount(this_month, "今月の金額")
    _check_amount(last_month, "前月の金額")
    # 前月が 0 円だと割合を決められないので、エラーにする
    if last_month == 0:
        raise ValueError("前月の金額が 0 円のため割合を出せません")
    # 今月から前月を引いて差を求める
    difference = this_month - last_month
    # 差を前月で割り、百分率にして小数第一位で四捨五入する
    percent = (Decimal(difference) * 100 / Decimal(last_month)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    return {"difference": difference, "percent": percent}
