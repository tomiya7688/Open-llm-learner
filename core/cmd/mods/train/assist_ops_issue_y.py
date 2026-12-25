"""Issue #157 (TSN) の補助操作。

params の辞書を受け取り、issue157_tsn_ref の関数を呼ぶ薄いラッパーを提供する。
"""

from issue157_tsn_ref import compare_runs, plan_small_ref


# {"責務":"比較操作の入力を検証し、compare_runs の結果を返す","処理":["params が辞書かを確認する","runs キーの有無を確認する","compare_runs を呼び出す"],"引数":{"params":"runs キーを持つ辞書"},"戻り値":"result キーに compare_runs の結果を持つ辞書","エラー":"params が辞書でない場合は TypeError、runs が無い場合は ValueError"}
def run_tsn_compare(params):
    # 引数の型を確認する
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")
    # 必須キーの有無を確認する
    if "runs" not in params:
        raise ValueError("runs キーが必要です")
    return {"result": compare_runs(params["runs"])}


# {"責務":"計画操作の入力を検証し、plan_small_ref の結果を返す","処理":["params が辞書かを確認する","budget と layers キーの有無を確認する","plan_small_ref を呼び出す"],"引数":{"params":"budget と layers キーを持つ辞書"},"戻り値":"plan キーに plan_small_ref の結果を持つ辞書","エラー":"params が辞書でない場合は TypeError、必須キーが無い場合は ValueError"}
def run_tsn_plan(params):
    # 引数の型を確認する
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")
    # 必須キーの有無を確認する
    missing = [key for key in ("budget", "layers") if key not in params]
    if missing:
        raise ValueError(f"不足しているキーがあります: {', '.join(missing)}")
    return {"plan": plan_small_ref(params["budget"], params["layers"])}


# 操作名と実行関数の対応表
OPS = {
    "utility_tsn_compare": run_tsn_compare,
    "utility_tsn_plan": run_tsn_plan,
}
