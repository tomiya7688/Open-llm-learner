"""停止計画（stop_plan）を、要求の op として呼べるようにする入口です。"""

import stop_plan


# {"責務":{"run_stop_plan":"木と根から停止順を計算し、件数と手順の要約を返す。信号は送らない"},
#  "処理":["params が辞書かを確かめる","tree と root の両方があるかを確かめる","plan_stop で停止順を作る","stop_summary で要約にして返す"],
#  "引数":{"params":"要求の辞書。tree（pid から {parent, children} への辞書）と root（根の pid）を持つ"},
#  "戻り値":"{\"summary\": {\"count\": 件数, \"steps\": [手順の文]}}",
#  "副作用":"なし（信号は送らず、OS のプロセス表も読まない）",
#  "エラー":"params が辞書でなければ TypeError、項目の不足や不正は ValueError（日本語）"}
def run_stop_plan(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")
    missing = [key for key in ("tree", "root") if key not in params]
    if missing:
        raise ValueError(f"必要な項目がありません: {', '.join(missing)}")
    order = stop_plan.plan_stop(params["tree"], params["root"])
    return {"summary": stop_plan.stop_summary(order)}


# {"責務":{"OPS":"op 名と処理関数の対応表"},
#  "処理":["utility_stop_plan を run_stop_plan に対応づける"],
#  "引数":{},
#  "戻り値":"op 名から関数への辞書",
#  "副作用":"なし",
#  "エラー":"なし"}
OPS = {"utility_stop_plan": run_stop_plan}
