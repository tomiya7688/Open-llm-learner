# 再配分の場所を選ぶ重要度の分析（U550）。重みだけから FFN のチャネルと層の重要度を求め、再配分の割り当てを決める純関数を集める。
# 設計: docs/design/capacity-recycling.md の「統合学習と、再配分の場所を選ぶ分析」。学習ループへの接続は別の単位で行う。
import math

import prune


# {"責務":{"channel_importance":"FFN のチャネルごとの重要度（行の L2 ノルム × 次の層の列の L2 ノルム）を層ごとに求める"},
#  "処理":["prune._ffn_groups で層の組を挙げる","組ごとに行の二乗和を足し、次の層の列の二乗和と掛けて平方根を取る","0 のチャネルは重要度 0（空き）になる"],
#  "引数":{"state":"名前からテンソルへの辞書"},
#  "戻り値":{"layers":"層ごとの {down: 次の層の重みの名前, scores: チャネルごとの重要度のリスト} の列"},
#  "エラー":{"ValueError":"state が空か辞書でない時、FFN の組が無い時"},
#  "補足":["副作用なし。同じ入力は同じ結果になる"]}
def channel_importance(state):
    if not isinstance(state, dict) or not state:
        raise ValueError("state は空でない辞書で指定してください")
    groups = prune._ffn_groups(state)
    if not groups:
        raise ValueError("FFN の組が見つかりません")
    layers = []
    for g in groups:
        rows = sum(state[n].float().pow(2).sum(dim=1) for n in g["rows"])
        cols = state[g["down"]].float().pow(2).sum(dim=0)
        scores = (rows * cols).sqrt()
        if not bool(scores.isfinite().all()):
            raise ValueError("重みに有限でない値があります")
        layers.append({"down": g["down"], "scores": [float(v) for v in scores]})
    return {"layers": layers}


# {"責務":{"layer_report":"層ごとの重要度の要約（空きの数・残りの平均・合計）を並べる"},
#  "処理":["channel_importance で層ごとの得点を得る","得点が 0 のチャネルを空きとして数える","空きでないチャネルの平均と、全体の合計を求める"],
#  "引数":{"state":"名前からテンソルへの辞書"},
#  "戻り値":{"report":"層の順の {down, channels, free, mean_kept, total} の列"},
#  "補足":["平均の高い層ほど、残ったチャネルが重要で、容量の需要が大きいとみなす"]}
def layer_report(state):
    report = []
    for layer in channel_importance(state)["layers"]:
        s = layer["scores"]
        kept = [v for v in s if v > 0]
        report.append({"down": layer["down"], "channels": len(s), "free": len(s) - len(kept),
                       "mean_kept": (sum(kept) / len(kept)) if kept else 0.0, "total": float(sum(s))})
    return report


# {"責務":{"rank_layers":"層を、残ったチャネルの平均重要度の高い順に並べる（同点は層の順）"},
#  "処理":["layer_report で要約を得る","平均の降順、同点は添字の昇順で並べ替える"],
#  "引数":{"state":"名前からテンソルへの辞書"},
#  "戻り値":{"order":"層の添字の列（需要が大きい順）"},
#  "補足":["順位は決定的で、同じ入力は同じ順になる"]}
def rank_layers(state):
    rep = layer_report(state)
    return {"order": sorted(range(len(rep)), key=lambda i: (-rep[i]["mean_kept"], i))}


# {"責務":{"plan_allocation":"再配分の予算（チャネル数）を、需要の大きい層から、空きの数を上限にして割り当てる"},
#  "処理":["budget が非負の整数か検査する","rank_layers の順に、各層の空きの数と残りの予算の小さい方を割り当てる","割り当てた合計と、割り当てられなかった予算を数える"],
#  "引数":{"state":"名前からテンソルへの辞書","budget":"再配分するチャネル数の上限（既定は空きの全部）"},
#  "戻り値":{"allocation":"層の添字から割り当て数への辞書（0 の層は含めない）","assigned":"割り当てた合計","unassigned":"余った予算"},
#  "エラー":{"ValueError":"budget が負・整数でない時"},
#  "補足":["層ごとの割り当ては空きの数を超えず、合計は budget を超えない","budget が None なら空きの合計を予算とする"]}
def plan_allocation(state, budget=None):
    rep = layer_report(state)
    total_free = sum(r["free"] for r in rep)
    if budget is None:
        budget = total_free
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < 0:
        raise ValueError("budget は 0 以上の整数で指定してください")
    left, allocation = budget, {}
    for i in rank_layers(state)["order"]:
        take = min(rep[i]["free"], left)
        if take > 0:
            allocation[i] = take
            left -= take
    return {"allocation": allocation, "assigned": budget - left, "unassigned": left}


# {"責務":{"compare_importance":"二つの重みの重要度を層ごとに比べる（再配分の前後や、旧と新の比較）"},
#  "処理":["両方の layer_report を得る","層の数が違えば拒否する","層ごとの合計の差と、順位の入れ替わりを求める"],
#  "引数":{"before":"比べる元の state","after":"比べる先の state"},
#  "戻り値":{"delta_total":"層ごとの合計の差（after - before）","order_before":"元の順位","order_after":"先の順位","order_changed":"順位が変わったか"},
#  "エラー":{"ValueError":"層の数が違う時、入力が不正な時"},
#  "補足":["副作用なし。数値は有限であることを検査済み"]}
def compare_importance(before, after):
    a, b = layer_report(before), layer_report(after)
    if len(a) != len(b):
        raise ValueError("層の数が違うため比べられません")
    delta = [y["total"] - x["total"] for x, y in zip(a, b)]
    if not all(math.isfinite(d) for d in delta):
        raise ValueError("重要度が有限ではありません")
    ob, oa = rank_layers(before)["order"], rank_layers(after)["order"]
    return {"delta_total": delta, "order_before": ob, "order_after": oa, "order_changed": ob != oa}
