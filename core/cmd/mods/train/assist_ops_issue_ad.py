# 打ち切り方針の比較と活性化のバイト数見積もりを学習画面の操作として包む薄い層
# 各操作は dict で受けて dict で返す。学習もファイルも通信もしない
import iter_activation_bytes
import iter_stop_compare


# {"責務":"損失曲線に3つの打ち切り方針を当てはめ、比較結果を dict で返す","処理":["params が dict でなければ TypeError にする","必要な6つの項目の欠落を ValueError にする","iter_stop_compare.compare_stop_policies で比較する"],"引数":{"params":"{\"losses\": 損失の list, \"max_steps\": 上限, \"patience\": 連続回数, \"min_delta\": 最小減少量, \"time_per_step\": 1ステップの時間, \"time_budget\": 使える時間}"},"戻り値":"{\"result\": 方針名をキーにした止まるステップと損失の dict}","エラー":"params が dict でなければ TypeError。項目の欠落は ValueError（日本語）。値の不正は iter_stop_compare の例外をそのまま送出"}
def run_stop_compare(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 比較には6つの項目がすべて必要
    for key in ("losses", "max_steps", "patience", "min_delta", "time_per_step", "time_budget"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    result = iter_stop_compare.compare_stop_policies(
        params["losses"],
        params["max_steps"],
        params["patience"],
        params["min_delta"],
        params["time_per_step"],
        params["time_budget"],
    )
    return {"result": result}


# {"責務":"活性化の型を指定した推定バイト数を求め、dict で返す","処理":["params が dict でなければ TypeError にする","params_count・activation_count・dtype の欠落を ValueError にする","iter_activation_bytes.estimate_with_dtype で見積もる"],"引数":{"params":"{\"params_count\": パラメータ数, \"activation_count\": 活性化の要素数, \"dtype\": \"fp32\" などの型名}"},"戻り値":"{\"estimate\": {\"weights\", \"activations\", \"total\"} の dict}","エラー":"params が dict でなければ TypeError。項目の欠落は ValueError（日本語）。値の不正は iter_activation_bytes の例外をそのまま送出"}
def run_activation_bytes(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    # 見積もりには3つの項目がすべて必要
    for key in ("params_count", "activation_count", "dtype"):
        if key not in params:
            raise ValueError(f"'{key}' がありません")
    estimate = iter_activation_bytes.estimate_with_dtype(
        params["params_count"],
        params["activation_count"],
        params["dtype"],
    )
    return {"estimate": estimate}


# 学習画面の操作名と実行関数の対応表。登録はこの表を経由する
OPS = {
    "utility_stop_compare": run_stop_compare,
    "utility_activation_bytes": run_activation_bytes,
}
