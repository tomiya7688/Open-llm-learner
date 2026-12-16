#!/usr/bin/env python3
# 荷物の重さの合計と、上限を超えない範囲で先頭から積む量を求める純粋な関数。外部接続はしない。
# {"責務":{"load_sum":"荷物の重さの合計と、上限内に先頭から積める荷物の数と合計を求める"},
#  "処理":["重さが〇以上の数で、上限が〇以上の数かを確かめる","全体の合計を求める","先頭から順に、上限を超えるまで積む"],
#  "引数":{"weights":"荷物の重さの一覧","limit":"積載の上限"},
#  "戻り値":"合計・積んだ数・積んだ合計を持つ辞書",
#  "副作用":{}}


def _non_negative(value, name):
    # {"責務":{"_non_negative":"値が〇以上の数（真偽値を除く）かを確かめる"},"引数":{"value":"確かめる値","name":"エラー表示用の名前"},"戻り値":"なし","エラー":"数でない、負の場合は ValueError","副作用":{}}
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(name + " は数で与えてください")
    if value < 0:
        raise ValueError(name + " は〇以上にしてください")


def load_plan(weights, limit):
    # {"責務":{"load_plan":"荷物の合計と、上限を超えない範囲で先頭から積む量を求める"},"処理":["上限と各重さを確かめる","全体の合計を求める","先頭から順に足し、上限を超える荷物が出たところで止める"],"引数":{"weights":"荷物の重さ（〇以上の数）の一覧","limit":"積載の上限（〇以上の数）"},"戻り値":"{\"合計\": 全体の合計, \"積んだ数\": 積んだ荷物の数, \"積んだ合計\": 積んだ荷物の合計}","エラー":"上限や重さが数でない、負の場合は ValueError","補足":"上限を超える荷物で止めるため、後ろの軽い荷物は積まない","副作用":{}}
    _non_negative(limit, "上限")
    if not isinstance(weights, (list, tuple)):
        raise ValueError("荷物の重さは一覧で与えてください")
    for w in weights:
        _non_negative(w, "荷物の重さ")
    # 全体の合計は積めるかどうかに関係なく求める
    total = sum(weights)
    # 先頭から順に積み、上限を超える荷物で止める
    taken_count = 0
    taken_sum = 0
    for w in weights:
        if taken_sum + w > limit:
            break
        taken_sum += w
        taken_count += 1
    return {"合計": total, "積んだ数": taken_count, "積んだ合計": taken_sum}
