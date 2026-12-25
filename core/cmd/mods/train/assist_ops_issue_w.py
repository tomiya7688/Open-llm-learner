# Issue #155 の容量再利用計画を、学習の要求の op として呼べるようにする入口。
# issue155_reuse の計画関数を要求の辞書から呼び、結果を辞書で返す。

from issue155_reuse import plan_reuse, reuse_targets


# {"責務":"要求が dict か、必要な項目が揃っているかを検査する","処理":["params が dict か確かめる","必要な項目が無い時は、項目名を示して ValueError にする"],"引数":{"params":"要求の辞書","keys":"必要な項目名の list"},"戻り値":"なし","副作用":"なし","エラー":"dict でない時は TypeError、項目が無い時は ValueError を送出する"}
def _check_params(params, keys: list) -> None:
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")
    for key in keys:
        if key not in params:
            raise ValueError(f"必要な項目がありません: {key}")


# {"責務":"容量ユニットを保持・再利用・廃棄に振り分ける計画を要求から作って返す","処理":["params が dict か、units と need があるかを検査する","keep_min が無ければ 1 とする","plan_reuse に渡して計画を作る"],"引数":{"params":"{\"units\": [...], \"need\": {...}, \"keep_min\": 整数（任意、既定 1）}"},"戻り値":"{\"plan\": {\"keep\": [...], \"reuse\": [...], \"retire\": [...]}}","副作用":"なし","エラー":"params が dict でない時は TypeError、項目が無い時や値が不正な時は ValueError を送出する"}
def run_reuse_plan(params):
    _check_params(params, ["units", "need"])
    keep_min = params.get("keep_min", 1)
    return {"plan": plan_reuse(params["units"], params["need"], keep_min)}


# {"責務":"容量ユニットの計画から、能力ごとに まだ足りない数を要求から求めて返す","処理":["params が dict か、units と need があるかを検査する","plan_reuse で計画を作る","reuse_targets で能力ごとの不足数を求める"],"引数":{"params":"{\"units\": [...], \"need\": {...}}"},"戻り値":"{\"missing\": {能力名: 不足数}}","副作用":"なし","エラー":"params が dict でない時は TypeError、項目が無い時や値が不正な時は ValueError を送出する"}
def run_reuse_missing(params):
    _check_params(params, ["units", "need"])
    units = params["units"]
    need = params["need"]
    plan = plan_reuse(units, need)
    return {"missing": reuse_targets(plan, need, units)}


# 要求の op 名から、その処理関数への対応表。学習の入口からはこの表を引いて呼ぶ。
OPS = {
    "utility_reuse_plan": run_reuse_plan,
    "utility_reuse_missing": run_reuse_missing,
}
