"""Issue #170: パレート解と予算内の最良解を呼び出す補助操作の登録口。

OPS は操作名から実行関数への対応表で、引数は dict、結果は dict で返す。
外部への入出力や副作用はない。
"""

from issue170_pareto import best_under_budget, pareto_front


# {"責務":"引数が dict であることを確認する","処理":["params が dict か判定する"],"引数":{"params":"操作の引数"},"戻り値":"なし（不正時は例外）","エラー":"TypeError: dict でない時"}
def _require_dict(params):
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")


# {"責務":"引数に必要なキーが揃っているか確認する","処理":["必要キーを順に調べる","無いキーがあれば名前を示して例外を投げる"],"引数":{"params":"操作の引数 dict","keys":"必須キー名の一覧"},"戻り値":"なし（不正時は例外）","エラー":"ValueError: 必須キーが無い時"}
def _require_keys(params, keys):
    for key in keys:
        if key not in params:
            raise ValueError("必要なキーがありません: " + key)


# {"責務":"パレート解を求める操作を実行する","処理":["params が dict か確認する","points と objectives の有無を確認する","pareto_front で非支配解を求める"],"引数":{"params":"points（点の list）と objectives（(キー, 方向) の list）を持つ dict"},"戻り値":"{\"front\": パレート解の list}","エラー":"TypeError: params が dict でない時 / ValueError: 必須キーが無い、または目的関数や値が不正な時"}
def run_pareto(params):
    _require_dict(params)
    _require_keys(params, ["points", "objectives"])
    front = pareto_front(params["points"], params["objectives"])
    return {"front": front}


# {"責務":"予算内で目的値が最良の点を求める操作を実行する","処理":["params が dict か確認する","必須キーの有無を確認する","best_under_budget で最良の点を求める"],"引数":{"params":"points・limits・objective_key・direction を持つ dict"},"戻り値":"{\"best\": 最良の点、無ければ None}","エラー":"TypeError: params が dict でない時 / ValueError: 必須キーが無い、または方向・値が不正な時"}
def run_budget_best(params):
    _require_dict(params)
    _require_keys(params, ["points", "limits", "objective_key", "direction"])
    best = best_under_budget(
        params["points"],
        params["limits"],
        params["objective_key"],
        params["direction"],
    )
    return {"best": best}


# 操作名から実行関数への対応表。呼び出し側はこの表から操作を選ぶ。
OPS = {
    "utility_pareto": run_pareto,
    "utility_budget_best": run_budget_best,
}
