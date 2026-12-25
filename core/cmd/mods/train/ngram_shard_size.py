"""Issue #163 の分割の大きさを長さの分布から決める純粋関数群。

学習データの長さの列から、指定した分位点を最近傍順位法で求め、上限と下限で挟みます。
候補の中央値を分割の大きさとして返します。ファイルの入出力は行いません。
"""

import math


def _is_int(value):
    # 戻り値: bool を除く int 型なら True
    return isinstance(value, int) and not isinstance(value, bool)


def _is_quantile(value):
    # 戻り値: bool を除く数値で、(0, 1] に入るなら True
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value) and 0 < value <= 1


# {"責務":"長さの列の最近傍順位法による分位点を求める","処理":["整列済みの列の要素数 n を得る","順位を ceil(q × n) で求め、浮動小数の誤差を吸収する","順位を 1 から n の範囲に収める","順位の要素を返す"],"引数":{"sorted_lengths":"昇順に整列済みの長さの列","quantile":"分位点（(0, 1] の数）"},"戻り値":"分位点に対応する長さ（整数）","エラー":"例外は送出しない（入力は呼び出し側で検査済みとする）"}
def _nearest_rank(sorted_lengths, quantile):
    n = len(sorted_lengths)
    # 1e-9 は ceil が浮動小数の誤差で1つ先の順位になるのを防ぐための余裕
    rank = math.ceil(quantile * n - 1e-9)
    rank = min(max(rank, 1), n)
    return sorted_lengths[rank - 1]


# {"責務":"長さの分布から分割の大きさを提案する","処理":["lengths・lower・upper・quantiles の型と範囲を検査する","長さを昇順に整列する","各分位点を最近傍順位法で求め、lower から upper の範囲に収めて候補にする","候補の下側中央値を size として返す"],"引数":{"lengths":"正の整数の長さのリスト（空でない）","lower":"分割の大きさの下限（1以上の整数）","upper":"分割の大きさの上限（lower 以上の整数）","quantiles":"分位点のリスト（各要素は (0, 1] の有限な数）"},"戻り値":"{\"size\": 候補の下側中央値, \"candidates\": 分位点に対応する候補のリスト} の dict","エラー":"型が不正なら TypeError、空や範囲外、1 <= lower <= upper を満たさない場合は ValueError"}
def propose_shard_size(lengths, lower, upper, quantiles):
    # 型の検査は範囲の検査より先に行い、bool を整数として扱わない
    if not isinstance(lengths, list):
        raise TypeError("lengths はリストで指定してください。")
    if not _is_int(lower):
        raise TypeError("lower は整数で指定してください。")
    if not _is_int(upper):
        raise TypeError("upper は整数で指定してください。")
    if not isinstance(quantiles, list):
        raise TypeError("quantiles はリストで指定してください。")
    if not lengths:
        raise ValueError("lengths が空です。")
    for position, value in enumerate(lengths):
        if not _is_int(value):
            raise TypeError(f"lengths の {position} 番目は整数で指定してください。")
        if value < 1:
            raise ValueError(f"lengths の {position} 番目は1以上で指定してください。")
    if lower < 1 or lower > upper:
        raise ValueError("1 <= lower <= upper を満たす必要があります。")
    if not quantiles:
        raise ValueError("quantiles が空です。")
    for position, value in enumerate(quantiles):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"quantiles の {position} 番目は数値で指定してください。")
        if not _is_quantile(value):
            raise ValueError(f"quantiles の {position} 番目は (0, 1] の有限な数で指定してください。")
    sorted_lengths = sorted(lengths)
    # 候補は元の分位点の順序を保ち、上限と下限の範囲に収める
    candidates = []
    for quantile in quantiles:
        value = _nearest_rank(sorted_lengths, quantile)
        candidates.append(min(max(value, lower), upper))
    # 候補の中央値は整数のまま返すため、偶数個のときは小さい方を取る
    middle = sorted(candidates)[(len(candidates) - 1) // 2]
    return {"size": middle, "candidates": candidates}
