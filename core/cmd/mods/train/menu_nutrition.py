#!/usr/bin/env python3
# 献立の食材と量から、エネルギーの目安（kcal）を求める純粋な関数。食品の表にない食品は推測せず警告にする。
import math


def _check_non_negative_number(value, label):
    # {"責務":{"_check_non_negative_number":"0 以上の有限の数であることを検証する"},"処理":["bool を除外する","int または float か確かめる","有限で 0 以上か確かめる"],"引数":{"value":"検証する値","label":"エラー文に使う項目名"},"戻り値":{"number":"float にした値"},"エラー":{"ValueError":"数でない・負・無限大・NaN"},"副作用":{}}
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%sは数で指定してください: %r" % (label, value))
    # 無限大と NaN は計算できないので拒否する
    if not math.isfinite(value):
        raise ValueError("%sは有限の数で指定してください: %r" % (label, value))
    if value < 0:
        raise ValueError("%sは 0 以上で指定してください: %r" % (label, value))
    return float(value)


def menu_energy(items, table):
    # {"責務":{"menu_energy":"献立の食材と量からエネルギーの目安（kcal）と警告の一覧を返す"},"処理":["食品の表の値を検証する","食材の行を順に見る","表にある食品は量から kcal を足す","表にない食品は計算から外し警告を積む"],"引数":{"items":"(食品名, 量 g) の組の列","table":"食品名をキー、100g あたりの kcal を値とする辞書"},"戻り値":{"energy_kcal":"表にある食品の合計 kcal（float）","warnings":"表にない食品ごとの警告文の一覧（出現順）"},"エラー":{"ValueError":"食品名・量・表の値の形式が不正"},"副作用":{},"補足":["表にない食品の kcal は推測せず 0 として扱い、警告にする","入力の列と辞書は変更しない"]}
    # 食品の表の値を先に検証する
    if not isinstance(table, dict):
        raise ValueError("食品の表は辞書で指定してください")
    for food, per_100g in table.items():
        if not isinstance(food, str) or not food:
            raise ValueError("食品名は空でない文字列で指定してください: %r" % (food,))
        _check_non_negative_number(per_100g, "食品の表の kcal（%s）" % food)

    # 合計 kcal と警告の一覧
    total = 0.0
    warnings = []
    for row in items:
        # 行は (食品名, 量) の 2 要素でなければならない
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("各行は (食品名, 量 g) の組で指定してください: %r" % (row,))
        food, grams = row
        if not isinstance(food, str) or not food:
            raise ValueError("食品名は空でない文字列で指定してください: %r" % (food,))
        grams = _check_non_negative_number(grams, "量（%s）" % food)
        # 表にない食品は kcal を推測せず、警告として返す
        if food not in table:
            warnings.append("表にない食品のため計算から外しました: %s" % food)
            continue
        # 100g あたりの kcal を量に比例させて足す
        total += grams * float(table[food]) / 100.0
    return total, warnings
