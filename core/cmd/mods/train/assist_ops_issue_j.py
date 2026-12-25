"""Issue #138 の補助操作（utility_weight_share・utility_early_exit）を提供するモジュールです。

各操作は dict を受け取り dict を返します。issue138_share の純粋関数を呼ぶだけで、
入力の形式の検査と、欠けたキーの報告を担当します。
"""

from issue138_share import early_exit_steps, memory_saving_ratio, shared_param_count, unroll_schedule


# {"責務":"引数 params が dict であることと、必要なキーがあることを検査する","処理":["params が dict か検査する","必要なキーが全て存在するか検査する","欠けたキーがあれば日本語のエラーにする"],"引数":{"params":"操作への入力 dict","required":"必要なキー名のリスト"},"戻り値":"None（検査を通った場合）","エラー":"params が dict でない時は TypeError、キーが欠けた時は ValueError（日本語）"}
def _require_keys(params, required):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    missing = [key for key in required if key not in params]
    if missing:
        raise ValueError("必要なキーがありません: " + ", ".join(missing))


# {"責務":"重み共有の構成（パラメータ数・ブロック対応表・削減率）を求める補助操作","処理":["params が dict で layers と unique_blocks を持つか検査する","params_per_block は省略時に 1 を使う","shared_param_count・unroll_schedule・memory_saving_ratio を呼ぶ","3 つの結果を 1 つの dict にまとめる"],"引数":{"params":"{\"layers\": 層数, \"unique_blocks\": ブロック数, \"params_per_block\": 省略可（既定 1）}"},"戻り値":"{\"params\": パラメータ数, \"schedule\": ブロック番号のリスト, \"saving\": 削減率}","エラー":"params が dict でない時は TypeError、キーが無い・値が不正な時は ValueError（日本語）"}
def run_weight_share(params):
    _require_keys(params, ["layers", "unique_blocks"])
    params_per_block = params.get("params_per_block", 1)
    return {
        "params": shared_param_count(
            params["layers"], params["unique_blocks"], params_per_block
        ),
        "schedule": unroll_schedule(params["layers"], params["unique_blocks"]),
        "saving": memory_saving_ratio(params["layers"], params["unique_blocks"]),
    }


# {"責務":"信頼度の列から早期終了までの反復数を求める補助操作","処理":["params が dict で confidences と threshold を持つか検査する","early_exit_steps で反復数を求める"],"引数":{"params":"{\"confidences\": 信頼度のリスト, \"threshold\": 閾値}"},"戻り値":"{\"steps\": 実行した反復数（int）}","エラー":"params が dict でない時は TypeError、キーが無い・値が不正な時は ValueError（日本語）"}
def run_early_exit(params):
    _require_keys(params, ["confidences", "threshold"])
    steps = early_exit_steps(params["confidences"], params["threshold"])
    return {"steps": steps}


# 操作名から実装関数への対応表（Issue #138 の補助操作）
OPS = {
    "utility_weight_share": run_weight_share,
    "utility_early_exit": run_early_exit,
}
