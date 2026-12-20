# Layer Dropping（Issue #142）の層選択計画を作る。学習時に各層を確率 keep_prob で実行し、それ以外を飛ばす。
# 外部への通信・保存は行わない。乱数は random.Random(seed) だけを使い、同じ seed なら同じ結果になる。
# 先頭と末尾の層は必ず実行する。

import math
import random


# {"責務":{"_check_keep_prob":"keep_prob が 0 より大きく 1 以下の有限の実数か検査する"},
#  "引数":{"keep_prob":"層を実行する確率"},
#  "エラー":"数でない、bool、nan・無限大、0 以下、または 1 より大きい時は ValueError"}
def _check_keep_prob(keep_prob):
    if isinstance(keep_prob, bool) or not isinstance(keep_prob, (int, float)):
        raise ValueError("keep_prob は数で指定してください")
    if math.isnan(keep_prob) or math.isinf(keep_prob):
        raise ValueError("keep_prob は有限の数で指定してください")
    if keep_prob <= 0 or keep_prob > 1:
        raise ValueError("keep_prob は 0 より大きく 1 以下で指定してください")


# {"責務":{"_check_n_layer":"層の数が 1 以上の整数か検査する"},
#  "引数":{"n_layer":"層の数"},
#  "エラー":"整数でない、bool、または 1 未満の時は ValueError"}
def _check_n_layer(n_layer):
    if isinstance(n_layer, bool) or not isinstance(n_layer, int):
        raise ValueError("n_layer は整数で指定してください")
    if n_layer < 1:
        raise ValueError("n_layer は 1 以上で指定してください")


# {"責務":{"drop_mask":"層ごとに実行（True）か飛ばす（False）かを決めた bool の列を作る"},
#  "引数":{"n_layer":"層の数（1 以上の整数）","keep_prob":"中間層を実行する確率（0 より大きく 1 以下）","seed":"乱数の種"},
#  "処理":"先頭と末尾は常に True。中間の各層は random.Random(seed) の一様乱数が keep_prob 未満なら True にする。",
#  "戻り値":"長さ n_layer の bool のリスト",
#  "エラー":"n_layer が整数でない・1 未満、または keep_prob が不正な時は ValueError",
#  "補足":"keep_prob が 1 の時は全部 True になる。n_layer が 1 の時は先頭かつ末尾の 1 層だけになり True。"}
def drop_mask(n_layer, keep_prob, seed):
    _check_n_layer(n_layer)
    _check_keep_prob(keep_prob)
    rng = random.Random(seed)
    mask = [True] * n_layer
    # 先頭（0）と末尾（n_layer - 1）は乱数を使わず必ず実行する。
    for i in range(1, n_layer - 1):
        mask[i] = rng.random() < keep_prob
    return mask
