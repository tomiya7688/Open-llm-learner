# 段階蒸留の教師切替計画を作る純粋な関数（Issue #142）。外部依存は標準ライブラリだけ。
# {"責務":{"module":"段階蒸留で教師を切り替える step の区間を、教師の割合から計算する"}}
import math

# 割合の合計が 1 からこの値以内なら 1 とみなす（浮動小数点の誤差を許す）
_RATIO_SUM_TOLERANCE = 1e-9


# {"責務":{"stage_plan":"教師の割合の列から、各段階の開始と終了の step を求める"},
#  "処理":["入力を検査する","割合の累積を total_steps に掛けて境界 step を求める","最後の境界を total_steps に揃える"],
#  "引数":{"total_steps":"学習の総 step 数（1 以上の int）","stages":"(教師の名前, 割合) の列。割合は 0 より大きく 1 以下で、合計は 1"},
#  "戻り値":"(教師の名前, 開始 step, 終了 step) の list。区間は [開始, 終了) の半開区間",
#  "副作用":"なし",
#  "エラー":{"ValueError":["total_steps が 1 未満","stages が空","割合が 0 より大きく 1 以下でない","割合の合計が 1 でない"]},
#  "補足":"境界は四捨五入で求め、最後の段階の終了は必ず total_steps になる"}
def stage_plan(total_steps, stages):
    # 総 step 数の検査: int でなく、1 未満のものは計画できないので拒否する
    if isinstance(total_steps, bool) or not isinstance(total_steps, int):
        raise ValueError("total_steps は int である必要があります")
    if total_steps < 1:
        raise ValueError("total_steps は 1 以上である必要があります")

    stage_list = list(stages)
    if not stage_list:
        raise ValueError("stages が空です")

    # 各段階の割合を検査し、名前と割合の組を取り出す
    names = []
    ratios = []
    for name, ratio in stage_list:
        if not (0 < ratio <= 1):
            raise ValueError("割合は 0 より大きく 1 以下である必要があります")
        names.append(name)
        ratios.append(float(ratio))

    # 割合の合計が 1 でなければ、段階の境界が total_steps に揃わないので拒否する
    if abs(sum(ratios) - 1.0) > _RATIO_SUM_TOLERANCE:
        raise ValueError("割合の合計は 1 である必要があります")

    # 割合の累積を総 step 数に掛けて、各段階の終了 step（境界）を求める
    plan = []
    cumulative = 0.0
    start = 0
    last_index = len(names) - 1
    for index, (name, ratio) in enumerate(zip(names, ratios)):
        cumulative += ratio
        if index == last_index:
            # 最後の段階は浮動小数点の誤差を避けるため、必ず total_steps で終える
            end = total_steps
        else:
            end = int(math.floor(cumulative * total_steps + 0.5))
        plan.append((name, start, end))
        start = end
    return plan
