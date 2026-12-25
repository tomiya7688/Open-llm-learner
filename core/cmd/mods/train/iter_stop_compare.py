"""記録済みの損失曲線に対して、反復推論の打ち切り方針を比べる純粋関数です（I/Oは行いません）。

固定回数・停滞判定・時間予算の3方針を同じ損失列に当てはめ、どこで止まるかと、その時点の損失を返します。
"""

import math

# 損失の列の要素として扱う数値の型です（bool は除外します）。
_NUMBER_TYPES = (int, float)


# {"責務":"整数引数の型と下限を検査する","処理":["bool は整数として扱わないため先に除外する","int でなければ TypeError を送出する","下限未満なら ValueError を送出する"],"引数":{"name":"引数名（メッセージ用）","value":"検査対象の値","minimum":"許容する最小値"},"戻り値":"検査を通った値をそのまま返す","エラー":"型が不正なら TypeError、範囲外なら ValueError（日本語）"}
def _require_int(name, value, minimum):
    # bool は int の派生型なので、明示的に除外します。
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください。")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください。")
    return value


# {"責務":"有限な数値（bool を除く）の型と下限を検査する","処理":["bool を除外し、int か float であることを確かめる","有限であることを確かめる","下限未満なら ValueError を送出する"],"引数":{"name":"引数名（メッセージ用）","value":"検査対象の値","minimum":"許容する最小値（この値以上）"},"戻り値":"検査を通った値を float にして返す","エラー":"型が不正なら TypeError、非有限または下限未満なら ValueError（日本語）"}
def _require_finite_number(name, value, minimum):
    if isinstance(value, bool) or not isinstance(value, _NUMBER_TYPES):
        raise TypeError(f"{name} は数値で指定してください。")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください。")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください。")
    return float(value)


# {"責務":"損失の列が空でなく、すべて有限の数値であることを検査する","処理":["list でなければ TypeError を送出する","空なら ValueError を送出する","各要素を有限の数値として検査し、float の列にして返す"],"引数":{"losses":"記録済みの損失の列（非空の list）"},"戻り値":"float にそろえた損失の list","エラー":"list でなければ TypeError、空・非数・非有限なら ValueError（日本語）"}
def _checked_losses(losses):
    if not isinstance(losses, list):
        raise TypeError("losses は list で指定してください。")
    if len(losses) == 0:
        raise ValueError("losses は 1 件以上で指定してください。")
    checked = []
    for index, value in enumerate(losses):
        checked.append(_require_finite_number(f"losses[{index}]", value, -math.inf))
    return checked


# {"責務":"固定回数の方針で止まるステップ数と、その時点の損失を求める","処理":["損失の列の長さと max_steps の小さい方を止まるステップ数とする","そのステップの損失を final_loss にする"],"引数":{"losses":"検査済みの損失の列","max_steps":"上限ステップ数（1以上の int）"},"戻り値":"{\"stop_step\": 止まるステップ数, \"final_loss\": その時点の損失}","エラー":"引数の検査は呼び出し元で済ませる前提"}
def _fixed_policy(losses, max_steps):
    # 損失の列が短ければ、列の長さで止まります。
    stop_step = min(max_steps, len(losses))
    return {"stop_step": stop_step, "final_loss": losses[stop_step - 1]}


# {"責務":"停滞の方針で止まるステップ数と、その時点の損失を求める","処理":["max_steps までの損失の列を対象にする","2ステップ目から、直前との差（減少量）を改善量として順に調べる","直近 patience 個の改善量がすべて min_delta より小さくなった最初のステップで止まる","該当がなければ対象の末尾で止まる"],"引数":{"losses":"検査済みの損失の列","max_steps":"上限ステップ数（1以上の int）","patience":"停滞とみなすまでに必要な連続した小さい改善の数（1以上の int）","min_delta":"改善とみなす最小の減少量（0以上の数）"},"戻り値":"{\"stop_step\": 止まるステップ数, \"final_loss\": その時点の損失}","エラー":"引数の検査は呼び出し元で済ませる前提"}
def _plateau_policy(losses, max_steps, patience, min_delta):
    # 対象は上限と列の長さの小さい方までです。
    window = losses[: min(max_steps, len(losses))]
    # 連続して小さかった改善の数を数えます。
    small_run = 0
    for step in range(2, len(window) + 1):
        improvement = window[step - 2] - window[step - 1]
        if improvement < min_delta:
            small_run += 1
        else:
            small_run = 0
        # 直近 patience 個がすべて小さければ、このステップで止めます。
        if small_run >= patience:
            return {"stop_step": step, "final_loss": window[step - 1]}
    # 停滞しなければ、対象の末尾まで回します。
    return {"stop_step": len(window), "final_loss": window[-1]}


# {"責務":"時間予算の方針で止まるステップ数と、その時点の損失を求める","処理":["予算を1ステップの時間で割り、切り捨てた回数を求める","損失の列の長さで頭打ちにする","少なくとも1ステップは実行したものとして、その時点の損失を返す"],"引数":{"losses":"検査済みの損失の列","time_per_step":"1ステップの時間（0より大きい数）","time_budget":"使える時間の合計（0以上の数）"},"戻り値":"{\"stop_step\": 止まるステップ数（1以上）, \"final_loss\": その時点の損失}","エラー":"引数の検査は呼び出し元で済ませる前提"}
def _time_policy(losses, time_per_step, time_budget):
    # 予算で回せる回数を切り捨てで求めます。
    affordable = math.floor(time_budget / time_per_step)
    # 1 ステップも回らない予算でも、評価できるよう 1 ステップは実行します。
    stop_step = max(1, min(affordable, len(losses)))
    return {"stop_step": stop_step, "final_loss": losses[stop_step - 1]}


# {"責務":"同じ損失曲線に3つの打ち切り方針を当てはめ、止まるステップと損失を比べられる形で返す","処理":["損失の列・上限・停滞・時間の引数を検査する","固定回数・停滞・時間予算の各方針で止まるステップを求める","方針名をキーにした dict にまとめて返す"],"引数":{"losses":"記録済みの損失の列（非空、すべて有限の数値）","max_steps":"上限ステップ数（1以上の int）","patience":"停滞とみなす連続回数（1以上の int）","min_delta":"改善とみなす最小の減少量（0以上の有限な数）","time_per_step":"1ステップの時間（0より大きい有限な数）","time_budget":"使える時間の合計（0以上の有限な数）"},"戻り値":"{\"fixed\": {...}, \"plateau\": {...}, \"time\": {...}}。各値は {\"stop_step\": int, \"final_loss\": float}","エラー":"型が不正なら TypeError、範囲外または非有限なら ValueError（日本語）"}
def compare_stop_policies(losses, max_steps, patience, min_delta, time_per_step, time_budget):
    checked = _checked_losses(losses)
    _require_int("max_steps", max_steps, 1)
    _require_int("patience", patience, 1)
    min_delta_value = _require_finite_number("min_delta", min_delta, 0)
    # 0 より大きい必要があるため、下限は小さな正の値で検査します。
    step_time = _require_finite_number("time_per_step", time_per_step, 0)
    if step_time <= 0:
        raise ValueError("time_per_step は 0 より大きい有限の数で指定してください。")
    budget = _require_finite_number("time_budget", time_budget, 0)

    return {
        "fixed": _fixed_policy(checked, max_steps),
        "plateau": _plateau_policy(checked, max_steps, patience, min_delta_value),
        "time": _time_policy(checked, step_time, budget),
    }
