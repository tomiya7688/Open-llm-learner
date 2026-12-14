#!/usr/bin/env python3
# 得点の集計（合計・平均・最高・最低）と順位付け（同点は同順位）を行う標準ライブラリだけの小さな道具（U2307）。
# {"責務":{"score_tools":"得点の列を Decimal で集計し、選手の得点を高い順に順位付けする"},
#  "処理":["数値を Decimal に変換して誤差を避ける","集計と順位付けを行う","不正な入力は ValueError か TypeError で拒否する"],
#  "引数":{},"戻り値":{},"副作用":{}}
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

_CENT = Decimal("0.01")


# {"責務":{"_to_decimal":"数値 1 つを有限の Decimal に変換する"},
#  "処理":["bool を数値として扱わない","int と Decimal はそのまま、float は文字列経由で Decimal にする","NaN と無限大を拒否する"],
#  "引数":{"value":"変換する数値（int・float・Decimal）"},
#  "戻り値":{"Decimal":"変換後の有限の値"},
#  "エラー":{"TypeError":"数値でない（bool を含む）","ValueError":"NaN または無限大"},
#  "補足":["float は str 経由で変換し、0.1 などを二進の誤差なしで扱う"]}
def _to_decimal(value):
    # 真偽値は int の下位型だが、得点としては受け付けない
    if isinstance(value, bool):
        raise TypeError("得点は数値で指定してください")
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, int):
        result = Decimal(value)
    elif isinstance(value, float):
        # float を直接渡すと二進の誤差が入るため、表示文字列を経由する
        try:
            result = Decimal(str(value))
        except InvalidOperation as exc:
            raise ValueError("得点は有限の数値で指定してください") from exc
    else:
        raise TypeError("得点は数値で指定してください")
    # 有限でない値（NaN・無限大）は集計できないので拒否する
    if not result.is_finite():
        raise ValueError("得点は有限の数値で指定してください")
    return result


# {"責務":{"summarize_scores":"得点の列から合計・平均・最高・最低・件数と日本語の要約を作る"},
#  "処理":["空と負の得点を拒否する","全件を Decimal に変換して合計と件数を数える","平均を小数第2位まで ROUND_HALF_UP で丸める","最高・最低と日本語の1行の要約を作る"],
#  "引数":{"scores":"得点の列（int・float・Decimal の反復可能なもの）"},
#  "戻り値":{"total":"合計（Decimal）","mean":"平均（Decimal、小数第2位まで）","max":"最高点（Decimal）","min":"最低点（Decimal）","count":"件数（int）","display":"日本語の1行の要約"},
#  "エラー":{"ValueError":"得点が空、または負の得点がある","TypeError":"数値でない得点がある"},
#  "補足":["平均は小数第2位まで ROUND_HALF_UP（四捨五入）で丸める"]}
def summarize_scores(scores):
    # 得点を先に全て変換し、空と負の値をここで検査する
    values = [_to_decimal(s) for s in scores]
    if not values:
        raise ValueError("得点が空です")
    if any(v < 0 for v in values):
        raise ValueError("負の得点は扱えません")

    count = len(values)
    total = sum(values, Decimal(0))
    # 平均は割り算の後に小数第2位で四捨五入する
    mean = (total / count).quantize(_CENT, rounding=ROUND_HALF_UP)
    highest = max(values)
    lowest = min(values)
    display = f"件数{count}、合計{total}、平均{mean}、最高{highest}、最低{lowest}"
    return {
        "total": total,
        "mean": mean,
        "max": highest,
        "min": lowest,
        "count": count,
        "display": display,
    }


# {"責務":{"rank_players":"選手の得点を高い順に並べ、同点は同順位（1224 方式）で順位を付ける"},
#  "処理":["各選手の name と score を検査する","名前の重複を拒否する","得点の降順（同点は名前の昇順）に並べる","直前と得点が同じなら直前の順位を使い、違えば通し番号を順位にする"],
#  "引数":{"players":"[{\"name\": str, \"score\": 数値}] の列"},
#  "戻り値":{"ranking":"[{\"rank\": int, \"name\": str, \"score\": 元の得点} ] の列（順位の昇順）"},
#  "エラー":{"ValueError":"名前が重複している、または name・score が無い","TypeError":"name が文字列でない、または score が数値でない"},
#  "補足":["1224 方式: 同点の 90, 90 の次は 3 位になる","負の得点は拒否しない（仕様に定めがないため）"]}
def rank_players(players):
    # 名前の重複と項目の欠落を先に検査する
    seen = set()
    entries = []
    for player in players:
        if "name" not in player or "score" not in player:
            raise ValueError("選手には name と score が必要です")
        name = player["name"]
        if not isinstance(name, str):
            raise TypeError("name は文字列で指定してください")
        if name in seen:
            raise ValueError(f"名前が重複しています: {name}")
        seen.add(name)
        entries.append((_to_decimal(player["score"]), name, player["score"]))

    # 得点の降順、同点は名前の昇順で安定させる
    entries.sort(key=lambda e: (-e[0], e[1]))

    ranking = []
    previous_score = None
    current_rank = 0
    for position, (score, name, original) in enumerate(entries, start=1):
        # 得点が直前と違う時だけ、通し番号を新しい順位にする（同点は同じ順位）
        if previous_score is None or score != previous_score:
            current_rank = position
            previous_score = score
        ranking.append({"rank": current_rank, "name": name, "score": original})
    return ranking
