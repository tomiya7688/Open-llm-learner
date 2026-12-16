#!/usr/bin/env python3
# 点数の一覧から平均・最高・最低・点数ごとの人数を求める純粋な関数。外部接続はしない。
# {"責務":{"score_stats":"点数の一覧の平均（小数第一位）、最高、最低、点数ごとの人数を求める"},
#  "処理":["一覧が空でなく、すべて整数かを確かめる","合計を整数のまま求め、平均を小数第一位で四捨五入する","最高と最低を求める","点数ごとの人数を数える"],
#  "引数":{"scores":"点数（整数）の一覧"},"戻り値":"平均・最高・最低・点数ごとの人数を持つ辞書",
#  "副作用":{}}

from collections import Counter
from decimal import Decimal, ROUND_HALF_UP


def _check_scores(scores):
    # {"責務":{"_check_scores":"点数の一覧が空でなく、すべて整数かを確かめる"},"引数":{"scores":"点数の一覧"},"戻り値":"なし","エラー":"空、一覧でない、整数でない値（真偽値を含む）があると ValueError","副作用":{}}
    if not isinstance(scores, (list, tuple)):
        raise ValueError("点数は一覧で与えてください")
    if len(scores) == 0:
        raise ValueError("点数の一覧が空です")
    for s in scores:
        # 真偽値は整数の一種だが点数として扱わない
        if isinstance(s, bool) or not isinstance(s, int):
            raise ValueError("点数は整数で与えてください: " + repr(s))


def score_summary(scores):
    # {"責務":{"score_summary":"点数の平均・最高・最低・点数ごとの人数を返す"},"処理":["一覧を確かめる","合計と件数から平均を求め、小数第一位で四捨五入する","最高と最低を求める","点数ごとの人数を数える"],"引数":{"scores":"点数（整数）の一覧"},"戻り値":"{\"平均\": 小数第一位の Decimal, \"最高\": 整数, \"最低\": 整数, \"人数\": {点数: 人数}}","エラー":"空の一覧、整数でない値があると ValueError","補足":"区分の境界は設計書に無いため、点数ごとの人数を分布とする","副作用":{}}
    _check_scores(scores)
    # 平均は Decimal で求め、浮動小数点の誤差を避けて四捨五入する
    mean = (Decimal(sum(scores)) / Decimal(len(scores))).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
    # 点数ごとの人数を分布として数える
    distribution = dict(sorted(Counter(scores).items()))
    return {
        "平均": mean,
        "最高": max(scores),
        "最低": min(scores),
        "人数": distribution,
    }
