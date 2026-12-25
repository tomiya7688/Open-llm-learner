# Issue #142 の蒸留・可変容量の計算を、補助操作の辞書（OPS）から呼べるようにする薄い層。
# {"責務":{"module":"distill_schedule_v2 の計算関数を params の dict 経由で呼び出す。学習ループには組み込まない"}}
from distill_schedule_v2 import capacity_schedule, mix_weight


# {"責務":"params から必要な値を取り出し、欠けていないことを確かめる","処理":["params が dict か検査する","必要なキーが全て揃っているか検査する"],"引数":{"params":"操作の入力 dict","keys":"必須キーの名前の列"},"戻り値":"なし","副作用":"なし","エラー":{"TypeError":["params が dict でない"],"ValueError":["必須キーが欠けている"]}}
def _require_keys(params, keys):
    # 入力の型検査: dict 以外は受け付けない
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")

    # 欠けているキーを列挙し、1 つでもあれば日本語のエラーにする
    missing = [key for key in keys if key not in params]
    if missing:
        raise ValueError("必須キーが不足しています: " + ", ".join(missing))


# {"責務":"蒸留の教師割合を params から計算する","処理":["必須キーを検査する","teacher_first を既定値 True で補う","mix_weight で教師の割合を求める"],"引数":{"params":"{\"step\": int, \"total_steps\": int, \"teacher_first\": bool（省略時 True）}"},"戻り値":"{\"mix\": float}","副作用":"なし","エラー":{"TypeError":["params が dict でない"],"ValueError":["step または total_steps が無い","mix_weight の条件を満たさない"]}}
def run_distill_mix(params):
    # 必須キーの検査: step と total_steps は必ず要る
    _require_keys(params, ("step", "total_steps"))

    # teacher_first は省略可能で、省略時は教師優先とする
    teacher_first = params.get("teacher_first", True)
    mix = mix_weight(params["step"], params["total_steps"], teacher_first=teacher_first)
    return {"mix": mix}


# {"責務":"可変容量の幅の列を params から計算する","処理":["必須キーを検査する","capacity_schedule で step ごとの幅を求める"],"引数":{"params":"{\"total_steps\": int, \"min_width\": int, \"max_width\": int}"},"戻り値":"{\"widths\": list[int]}","副作用":"なし","エラー":{"TypeError":["params が dict でない"],"ValueError":["必須キーが無い","capacity_schedule の条件を満たさない"]}}
def run_capacity_schedule(params):
    # 必須キーの検査: 3 つの値が揃っていなければ計算しない
    _require_keys(params, ("total_steps", "min_width", "max_width"))

    widths = capacity_schedule(params["total_steps"], params["min_width"], params["max_width"])
    return {"widths": widths}


# 補助操作の名前から実行関数への対応表（呼び出し側はこの辞書を引く）
OPS = {
    "utility_distill_mix": run_distill_mix,
    "utility_capacity_schedule": run_capacity_schedule,
}
