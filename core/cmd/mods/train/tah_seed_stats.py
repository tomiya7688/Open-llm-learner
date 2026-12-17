#!/usr/bin/env python3
# TAH の試行（シードを変えた複数回）の結果を要約し、二つの条件を比べる。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 標準偏差は標本の標準偏差（n−1 で割る）とし、n が 1 の時は 0.0 とする
# 判断: 無限大（inf）の要素も NaN と同じく ValueError とする（平均や差が意味を持たないため）
# 判断: diff_stdev_pooled は両群の標本分散を自由度（na+nb−2）で重みづけした合併標準偏差とし、na+nb が 2 の時は 0.0 とする
# 判断: 値はすべて浮動小数点数で返す（n だけ整数）

import math


# {"責務":{"_check_values":"数の列であることと、各要素が有限の数であることを確かめる"},
#  "引数":{"values":"確かめる数の列","name":"引数名（エラー文用）"},
#  "戻り値":"なし（不正なら例外）",
#  "エラー":["列でない、または要素が数でない（bool を含む）時は TypeError","空の列、NaN、無限大を含む時は ValueError"],
#  "補足":["空の列は要約できないため拒否する"]}
def _check_values(values, name):
    if not isinstance(values, (list, tuple)):
        raise TypeError("%s は数の列（list または tuple）で指定してください" % name)
    if len(values) == 0:
        raise ValueError("%s が空です。少なくとも 1 件の数を指定してください" % name)
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("%s の要素は数で指定してください" % name)
        if math.isnan(value) or math.isinf(value):
            raise ValueError("%s に NaN または無限大は含められません" % name)


# {"責務":{"_mean":"数の列の平均を計算する"},
#  "引数":{"values":"確かめ済みの数の列（1 件以上）"},
#  "戻り値":"平均（浮動小数点数）",
#  "副作用":"なし",
#  "補足":["合計を件数で割る"]}
def _mean(values):
    total = 0.0
    for value in values:
        total += value
    return total / len(values)


# {"責務":{"_sample_variance":"数の列の標本分散を計算する"},
#  "引数":{"values":"確かめ済みの数の列","mean":"その平均"},
#  "戻り値":"標本分散（件数が 1 の時は 0.0）",
#  "副作用":"なし",
#  "補足":["偏差の二乗の和を件数 − 1 で割る"]}
def _sample_variance(values, mean):
    n = len(values)
    if n < 2:
        return 0.0
    squared = 0.0
    for value in values:
        squared += (value - mean) ** 2
    return squared / (n - 1)


# {"責務":{"summarize":"数の列の件数、平均、標準偏差、最小、最大をまとめる"},
#  "処理":["列と要素の型、有限性を確かめる","平均を求める","標本の標準偏差を求める（件数が 1 の時は 0.0）","最小と最大を求める"],
#  "引数":{"values":"数の列（1 件以上）"},
#  "戻り値":{"n":"件数（整数）","mean":"平均","stdev":"標本の標準偏差","min":"最小","max":"最大"},
#  "エラー":"values が列でない、空、要素が数でない、NaN や無限大を含む時は TypeError または ValueError",
#  "副作用":"なし",
#  "補足":["値は浮動小数点数で返す"]}
def summarize(values):
    _check_values(values, "values")
    mean = _mean(values)
    stdev = math.sqrt(_sample_variance(values, mean))
    return {
        "n": len(values),
        "mean": float(mean),
        "stdev": float(stdev),
        "min": float(min(values)),
        "max": float(max(values)),
    }


# {"責務":{"compare":"二つの条件の数の列を比べ、平均の差、合併標準偏差、平均の比を返す"},
#  "処理":["両方の列を確かめる","各列の平均と標本分散を求める","平均の差と平均の比を求める（mean(b) が 0 なら拒否）","両群の分散を自由度で重みづけした合併標準偏差を求める"],
#  "引数":{"a":"条件 a の数の列（1 件以上）","b":"条件 b の数の列（1 件以上）"},
#  "戻り値":{"diff_mean":"mean(a) − mean(b)","diff_stdev_pooled":"両群の合併標準偏差","ratio":"mean(a) ÷ mean(b)"},
#  "エラー":["どちらかが列でない、要素が数でない時は TypeError","どちらかが空、NaN や無限大を含む、mean(b) が 0 の時は ValueError"],
#  "副作用":"なし",
#  "補足":["na+nb が 2 の時（各 1 件）は合併標準偏差を 0.0 とする"]}
def compare(a, b):
    _check_values(a, "a")
    _check_values(b, "b")
    mean_a = _mean(a)
    mean_b = _mean(b)
    if mean_b == 0:
        raise ValueError("b の平均が 0 のため比を計算できません")

    na = len(a)
    nb = len(b)
    dof = na + nb - 2
    if dof == 0:
        pooled = 0.0
    else:
        weighted = (na - 1) * _sample_variance(a, mean_a) + (nb - 1) * _sample_variance(b, mean_b)
        pooled = math.sqrt(weighted / dof)

    return {
        "diff_mean": float(mean_a - mean_b),
        "diff_stdev_pooled": float(pooled),
        "ratio": float(mean_a / mean_b),
    }
