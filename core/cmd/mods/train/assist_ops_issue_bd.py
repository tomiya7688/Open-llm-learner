# 容量の再利用の計画（Issue #89）を、要求の op として呼べるようにする入口。学習の状態や資源には触れない。
import recycle_schedule


# {"責務":"要求の辞書から、容量の再利用の計画を立てる op の入口","処理":["要求が dict か確かめる","units・budget_params・rounds の項目が揃っているか確かめる","recycle_schedule.plan_recycle に渡し、結果を plan の項目に入れて返す"],"引数":{"params":"要求の辞書。units（単位の列）・budget_params（総パラメータ予算）・rounds（回数）を持つ"},"戻り値":"{\"plan\": plan_recycle の結果}","副作用":"なし。ファイルや通信には触れない","エラー":"params が dict でない時は TypeError。項目が足りない時や値が不正な時は ValueError（日本語）"}
def run_recycle_plan(params):
    if not isinstance(params, dict):
        raise TypeError("params は辞書（dict）で指定してください")
    for key in ("units", "budget_params", "rounds"):
        if key not in params:
            raise ValueError(f"{key} がありません")
    plan = recycle_schedule.plan_recycle(
        params["units"], params["budget_params"], params["rounds"]
    )
    return {"plan": plan}


# 利用できる op の一覧。キーが op の名前、値が処理の関数。
OPS = {"utility_recycle_plan": run_recycle_plan}
