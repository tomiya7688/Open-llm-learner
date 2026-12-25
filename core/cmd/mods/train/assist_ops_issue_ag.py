# メモリ配置の計画（memory_planner）を、要求の op として呼べるようにする入口です（Issue #55）。
import memory_planner


# {"責務":"メモリ配置の計画を要求の辞書から行い、計画と方式を返す","処理":["params が辞書かを確かめる","layers と capacity の両方があるかを確かめる","memory_planner.plan_placement に渡して計画を作る","計画の mode を取り出して結果に添える"],"引数":{"params":"要求の辞書。layers（[{name, mb}] の実行順の列）と capacity（容量の辞書）を持つ"},"戻り値":"{plan: 配置の辞書, mode: 方式の文字列}","副作用":"なし（重みや資源には触れない）","エラー":"params が辞書でなければ TypeError、項目の不足は ValueError（日本語）。層や容量の不正は memory_planner が ValueError を返す"}
def run_memory_plan(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")
    missing = [key for key in ("layers", "capacity") if key not in params]
    if missing:
        raise ValueError(f"必要な項目がありません: {', '.join(missing)}")
    plan = memory_planner.plan_placement(params["layers"], params["capacity"])
    return {"plan": plan, "mode": plan["mode"]}


# {"責務":"op 名と処理関数の対応表を提供する","処理":["utility_memory_plan を run_memory_plan に対応づける"],"引数":{},"戻り値":"op 名から関数への辞書","副作用":"なし","エラー":"なし"}
OPS = {"utility_memory_plan": run_memory_plan}
