# 数値の列の要約（件数・平均・標本の標準偏差）と、2 つの列の差と合併標準偏差を求める純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 値は int か float（bool は不可）で、有限な値（NaN と無限大は不可）のみ受け付ける
# 判断: 平均と標準偏差は math.fsum で足して求め、結果だけを小数第 4 位に丸める（途中の値は丸めない）
# 判断: 標準偏差は標本の標準偏差（n - 1 で割る）。n が 1 の時は 0.0 とする
# 判断: summarize は 1 件以上、compare は両方とも 2 件以上を要求する

from __future__ import annotations

import math


# {"責務":{"_check_values":"数値の列の型と有限性を確かめる"},
#  "処理":["値が list か確かめ、違えば TypeError にする","各要素が bool を除く int か float か確かめ、違えば TypeError にする","各要素が有限か確かめ、違えば ValueError にする"],
#  "引数":{"name":"エラー文に出す引数名","values":"確かめる数値の列"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"values が list でない時、要素が int か float でない時（bool を含む）","ValueError":"要素が NaN か無限大の時"},
#  "補足":["件数の確認は呼び出し側で行う（空の列の扱いが関数ごとに違うため）"]}
def _check_values(name: str, values) -> None:
    # 列そのものの型を確かめる
    if not isinstance(values, list):
        raise TypeError(name + " は list で指定してください")

    # 要素ごとに型と有限性を確かめる
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(name + "[" + str(index) + "] は int か float で指定してください")
        if not math.isfinite(value):
            raise ValueError(name + "[" + str(index) + "] は有限な値で指定してください")


# {"責務":{"_mean_and_var":"数値の列の平均と標本の分散を、丸めずに求める"},
#  "処理":["件数で割って平均を求める","件数が 2 以上なら、平均からの差の二乗の和を n - 1 で割って標本の分散を求める","件数が 1 なら分散は 0.0 にする"],
#  "引数":{"values":"確かめ済みの数値の列（1 件以上）"},
#  "戻り値":{"mean":"平均（float、丸めない）","var":"標本の分散（float、丸めない）"},
#  "副作用":"なし",
#  "エラー":{"ZeroDivisionError":"values が空の時（呼び出し側で防ぐ）"},
#  "補足":["math.fsum で足すため、要素の順序に影響されにくい"]}
def _mean_and_var(values: list) -> dict:
    # 件数と平均を求める
    n = len(values)
    mean = math.fsum(values) / n

    # 件数が 1 の時は分散を 0.0 にする（標本の分散は 2 件以上で定義される）
    if n == 1:
        var = 0.0
    else:
        var = math.fsum((value - mean) ** 2 for value in values) / (n - 1)

    return {"mean": mean, "var": var}


# {"責務":{"summarize":"数値の列の件数・平均・標本の標準偏差を返す"},
#  "処理":["values の型と有限性を確かめる","空の列なら ValueError にする","平均と標本の分散を求める","標準偏差を求め、平均と合わせて小数第 4 位に丸める"],
#  "引数":{"values":"数値の列（1 件以上、int か float、有限）"},
#  "戻り値":{"n":"件数（int）","mean":"平均（float、小数第 4 位に丸めた値）","stdev":"標本の標準偏差（float、小数第 4 位に丸めた値。件数が 1 の時は 0.0）"},
#  "副作用":"なし（引数の列は変えない）",
#  "エラー":{"TypeError":"values が list でない時、要素が int か float でない時（bool を含む）","ValueError":"values が空の時、要素が NaN か無限大の時"},
#  "補足":["件数が 1 の時の標準偏差は 0.0 とする（標本の標準偏差は 2 件以上で定義されるため、便宜上の値）"]}
def summarize(values: list[float]) -> dict:
    # 列の型と値を確かめる
    _check_values("values", values)

    # 空の列は要約できない
    if len(values) == 0:
        raise ValueError("values は 1 件以上で指定してください")

    # 平均と分散を求め、標準偏差は分散の平方根にする
    stats = _mean_and_var(values)
    stdev = math.sqrt(stats["var"])

    # 結果だけを小数第 4 位に丸める
    return {"n": len(values), "mean": round(stats["mean"], 4), "stdev": round(stdev, 4)}


# {"責務":{"compare":"2 つの数値の列の平均の差と合併標準偏差を返す"},
#  "処理":["a と b の型と有限性を確かめる","両方とも 2 件以上か確かめ、足りなければ ValueError にする","それぞれの平均と標本の分散を求める","平均の差（a − b）を求める","合併標準偏差の式で合併標準偏差を求める","両方を小数第 4 位に丸めて返す"],
#  "引数":{"a":"比べる数値の列 1（2 件以上）","b":"比べる数値の列 2（2 件以上）"},
#  "戻り値":{"diff":"mean(a) − mean(b)（float、小数第 4 位に丸めた値）","pooled_stdev":"合併標準偏差 sqrt(((na−1)·sa² + (nb−1)·sb²) ÷ (na + nb − 2))（float、小数第 4 位に丸めた値）"},
#  "副作用":"なし（引数の列は変えない）",
#  "エラー":{"TypeError":"a か b が list でない時、要素が int か float でない時（bool を含む）","ValueError":"a か b が 2 件未満の時、要素が NaN か無限大の時"},
#  "補足":["sa² と sb² は標本の分散（n - 1 で割った値）を使う","na + nb - 2 は 2 以上なので、0 で割ることはない"]}
def compare(a: list[float], b: list[float]) -> dict:
    # 両方の列の型と値を確かめる
    _check_values("a", a)
    _check_values("b", b)

    # 比べるには両方とも 2 件以上必要（標本の分散が定義されるため）
    if len(a) < 2 or len(b) < 2:
        raise ValueError("a と b は、それぞれ 2 件以上で指定してください")

    # それぞれの平均と標本の分散を求める（丸めは最後に行う）
    stats_a = _mean_and_var(a)
    stats_b = _mean_and_var(b)
    na = len(a)
    nb = len(b)

    # 平均の差と、合併標準偏差を求める
    diff = stats_a["mean"] - stats_b["mean"]
    pooled_var = ((na - 1) * stats_a["var"] + (nb - 1) * stats_b["var"]) / (na + nb - 2)
    pooled_stdev = math.sqrt(pooled_var)

    # 結果だけを小数第 4 位に丸める
    return {"diff": round(diff, 4), "pooled_stdev": round(pooled_stdev, 4)}
