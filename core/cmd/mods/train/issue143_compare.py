"""Issue #143 の公平比較（推論・選好学習・継続学習）で使う純粋な指標計算。

標準ライブラリのみを使い、モデルの実行や学習は行いません。
"""

import math

# {"責務":"数値列が空でない有限な数値のリストであることを検査する","処理":["値がリストまたはタプルで空でないことを確認する","各要素が bool でない int または float で有限値であることを確認する","範囲が指定されていれば各要素がその範囲内であることを確認する"],"引数":{"name":"エラー文に載せる引数名","values":"検査する値の列","lo":"許容する下限（省略時は範囲検査をしない）","hi":"許容する上限（省略時は範囲検査をしない）"},"戻り値":"None","エラー":"空・型不正・非有限・範囲外の時に ValueError を送出する"}
def _check_finite_list(name, values, lo=None, hi=None):
    # 空または list/tuple 以外は拒否する
    if not isinstance(values, (list, tuple)) or len(values) == 0:
        raise ValueError(f"{name} は空でないリストで指定してください。")
    for i, v in enumerate(values):
        # bool は int の部分型なので、明示的に拒否する
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"{name}[{i}] は数値で指定してください。")
        if not math.isfinite(v):
            raise ValueError(f"{name}[{i}] は有限の値で指定してください。")
        if lo is not None and (v < lo or v > hi):
            raise ValueError(f"{name}[{i}] は {lo} 以上 {hi} 以下で指定してください。")


# {"責務":"2つの数値列を要素ごとに比べ、勝敗と引き分けを数えて A の勝率を返す","処理":["両列を有限な数値の空でないリストとして検査する","長さが一致することを確認する","要素ごとに A が大きい・B が大きい・同点を数える","A の勝率を wins_a / (wins_a + wins_b) で求め小数4桁に丸める","両方の勝ちがゼロなら勝率を 0.5 とする"],"引数":{"a_scores":"A の評価値の列","b_scores":"B の評価値の列（a_scores と同じ長さ）"},"戻り値":"wins_a・wins_b・ties・rate_a を持つ dict","エラー":"空・型不正・非有限・長さ不一致の時に ValueError を送出する"}
def paired_win_rate(a_scores, b_scores):
    _check_finite_list("a_scores", a_scores)
    _check_finite_list("b_scores", b_scores)
    if len(a_scores) != len(b_scores):
        raise ValueError("a_scores と b_scores の長さが一致しません。")
    wins_a = 0
    wins_b = 0
    ties = 0
    # 同じ問題の A と B を対応づけて比べる
    for a, b in zip(a_scores, b_scores):
        if a > b:
            wins_a += 1
        elif b > a:
            wins_b += 1
        else:
            ties += 1
    decided = wins_a + wins_b
    # 勝敗が1つもない時は五分とみなす
    rate_a = 0.5 if decided == 0 else round(wins_a / decided, 4)
    return {"wins_a": wins_a, "wins_b": wins_b, "ties": ties, "rate_a": rate_a}


# {"責務":"学習前後の性能低下（忘却量）を、タスク平均で求める","処理":["before と after を [0,1] の有限な数値の空でないリストとして検査する","長さが一致することを確認する","タスクごとに before[i] - after[i] を求める","差の平均を小数4桁に丸めて返す"],"引数":{"before":"各タスクの学習前の性能（0 以上 1 以下）","after":"各タスクの学習後の性能（0 以上 1 以下、before と同じ長さ）"},"戻り値":"忘却量の平均（小数4桁）","エラー":"空・型不正・非有限・範囲外・長さ不一致の時に ValueError を送出する"}
def forgetting(before, after):
    _check_finite_list("before", before, 0.0, 1.0)
    _check_finite_list("after", after, 0.0, 1.0)
    if len(before) != len(after):
        raise ValueError("before と after の長さが一致しません。")
    # 正の値は性能の低下、負の値は性能の向上を表す
    diffs = [b - a for b, a in zip(before, after)]
    return round(sum(diffs) / len(diffs), 4)


# {"責務":"選好学習で採用された応答と不採用の応答の差（選好マージン）を平均で求める","処理":["chosen と rejected を有限な数値の空でないリストとして検査する","長さが一致することを確認する","要素ごとに chosen[i] - rejected[i] を求める","差の平均を返す（丸めはしない）"],"引数":{"chosen":"採用された応答の評価値の列","rejected":"不採用の応答の評価値の列（chosen と同じ長さ）"},"戻り値":"選好マージンの平均（float）","エラー":"空・型不正・非有限・長さ不一致の時に ValueError を送出する"}
def preference_margin(chosen, rejected):
    _check_finite_list("chosen", chosen)
    _check_finite_list("rejected", rejected)
    if len(chosen) != len(rejected):
        raise ValueError("chosen と rejected の長さが一致しません。")
    diffs = [c - r for c, r in zip(chosen, rejected)]
    return float(sum(diffs) / len(diffs))


# {"責務":"比較する手法の学習予算が公平（全て同じ整数で1以上）かを判定する","処理":["budgets が空でないリストであることを確認する","各要素が bool でない int であることを確認する","全要素が先頭の値と等しく、かつ 1 以上なら True を返す","それ以外（不一致・0 以下）は False を返す"],"引数":{"budgets":"手法ごとの学習予算（ステップ数などの整数）の列"},"戻り値":"公平なら True、そうでなければ False","エラー":"空・型不正（bool や非整数を含む）の時に ValueError を送出する"}
def fair_budget_check(budgets):
    if not isinstance(budgets, (list, tuple)) or len(budgets) == 0:
        raise ValueError("budgets は空でないリストで指定してください。")
    for i, b in enumerate(budgets):
        if isinstance(b, bool) or not isinstance(b, int):
            raise ValueError(f"budgets[{i}] は整数で指定してください。")
    first = budgets[0]
    # 全手法の予算が同じで、かつ学習が実際に行われる量（1以上）であることを求める
    return all(b == first for b in budgets) and first >= 1
