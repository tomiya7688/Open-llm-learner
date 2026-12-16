#!/usr/bin/env python3
# 薬の在庫の数と一日に使う量から、在庫が足りる残りの日数を切り捨てて返す純粋な関数。外部通信や保存はしない。
import math
from fractions import Fraction


def _check_number(value, label, allow_zero):
    # {"責務":{"_check_number":"数値の型と範囲を検証する"},"処理":["bool と数値以外を弾く","小数の場合は有限な値か確かめる","0 を許すかどうかで範囲を確かめる"],"引数":{"value":"検証する値","label":"エラー文に使う項目名","allow_zero":"0 を許すなら True"},"戻り値":{},"エラー":{"ValueError":"数値でない・有限でない・範囲外"},"副作用":{}}
    # bool は int の一種なので、数量としては先に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%sは数で指定してください: %r" % (label, value))
    # 小数の無限大と非数は、計算に使えないので弾く
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("%sは有限の数で指定してください: %r" % (label, value))
    # 0 を許さない項目は、0 以下を弾く
    if allow_zero and value < 0:
        raise ValueError("%sは 0 以上で指定してください: %r" % (label, value))
    if not allow_zero and value <= 0:
        raise ValueError("%sは 0 より大きい数で指定してください: %r" % (label, value))


# {"責務":{"stock_days_left":"在庫の数と一日に使う量から、在庫が足りる日数を切り捨てて返す"},"処理":["在庫の数と一日の量を検証する","二つの値を分数にして割り算を正確に行う","結果を切り捨てて整数にする"],"引数":{"stock":"在庫の数（0 以上の数）","daily_use":"一日に使う量（0 より大きい数）"},"戻り値":{"days":"在庫が足りる残りの日数（切り捨てた整数）"},"エラー":{"ValueError":"在庫が負・一日の量が 0 以下・数値でない"},"副作用":{},"補足":["浮動小数の誤差を避けるため分数で計算する","医療の判断はせず、在庫と日数の計算だけを行う"]}
def stock_days_left(stock, daily_use):
    # 引数の数と範囲を先に確かめる
    _check_number(stock, "在庫の数", allow_zero=True)
    _check_number(daily_use, "一日に使う量", allow_zero=False)
    # 分数で割り、誤差なしに在庫の日数を求める
    ratio = Fraction(stock) / Fraction(daily_use)
    # 足りる日数は切り捨てた整数にする
    return math.floor(ratio)
