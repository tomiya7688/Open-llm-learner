# 既存の純粋な関数 3 件（ベンチマークの集計・反復推論のメモリ見積もり・索引の分割計画）を学習画面の操作として包む薄い層
# 各操作は dict で受けて dict で返す。学習もファイルも通信もしない
import bench_suite
import iter_budget
import ngram_index_plan


# {"責務":"必要な鍵が params に揃っているかを確かめる","処理":["鍵の一覧を順に調べる","欠けている鍵があれば日本語の ValueError を送出する"],"引数":{"params":"操作の入力の dict","keys":"必要な鍵の一覧（文字列のリスト）"},"戻り値":"なし","エラー":"鍵が欠けている場合は ValueError（日本語）"}
def _require_keys(params, keys):
    # 必要な鍵を先頭から調べ、最初に見つかった欠落を報告する
    for key in keys:
        if key not in params:
            raise ValueError(f"'{key}' がありません")


# {"責務":"評価レコードの一覧を集計し、Markdown の表を dict で返す","処理":["params が dict でなければ TypeError にする","records の欠落を ValueError にする","bench_suite.summarize で集計し、to_markdown_table で表に整形する"],"引数":{"params":"{\"records\": [{\"task\", \"metric\", \"value\"}, ...]}"},"戻り値":"{\"markdown\": Markdown の表の文字列}","エラー":"params が dict でなければ TypeError。records の欠落は ValueError（日本語）。不正なレコードや空の一覧は bench_suite が送出する例外をそのまま伝える"}
def run_bench_summary(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    _require_keys(params, ("records",))
    return {"markdown": bench_suite.to_markdown_table(bench_suite.summarize(params["records"]))}


# {"責務":"反復推論のピークメモリを見積もるか、上限に収まる保持ステップ数を選び、結果を dict で返す","処理":["params が dict でなければ TypeError にする","mode の欠落と値を確かめる","estimate なら iter_budget.estimate_peak_bytes、choose なら iter_budget.choose_steps を呼ぶ"],"引数":{"params":"estimate のとき {\"mode\": \"estimate\", \"params\", \"bytes_per_param\", \"batch\", \"seq_len\", \"hidden\", \"steps_in_memory\", \"shared_weights\"}。choose のとき {\"mode\": \"choose\", \"limit_bytes\", \"params\", \"bytes_per_param\", \"batch\", \"seq_len\", \"hidden\", \"shared_weights\", \"max_steps\"}"},"戻り値":"estimate のとき {\"bytes\": int}、choose のとき {\"steps\": int}","エラー":"params が dict でなければ TypeError。mode の欠落・未知の mode・鍵の欠落は ValueError（日本語）。値の範囲外は iter_budget が送出する例外を伝える"}
def run_iter_budget(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    if "mode" not in params:
        raise ValueError("'mode' がありません")
    mode = params["mode"]
    if mode == "estimate":
        _require_keys(params, ("params", "bytes_per_param", "batch", "seq_len", "hidden", "steps_in_memory", "shared_weights"))
        bytes_ = iter_budget.estimate_peak_bytes(
            params["params"],
            params["bytes_per_param"],
            params["batch"],
            params["seq_len"],
            params["hidden"],
            params["steps_in_memory"],
            params["shared_weights"],
        )
        return {"bytes": bytes_}
    if mode == "choose":
        _require_keys(params, ("limit_bytes", "params", "bytes_per_param", "batch", "seq_len", "hidden", "shared_weights", "max_steps"))
        steps = iter_budget.choose_steps(
            params["limit_bytes"],
            params["params"],
            params["bytes_per_param"],
            params["batch"],
            params["seq_len"],
            params["hidden"],
            params["shared_weights"],
            params["max_steps"],
        )
        return {"steps": steps}
    raise ValueError("'mode' は \"estimate\" か \"choose\" で指定してください")


# {"責務":"索引の分割計画を作って検証するか、索引のバイト数を見積もり、結果を dict で返す","処理":["params が dict でなければ TypeError にする","mode の欠落と値を確かめる","plan なら ngram_index_plan.plan_shards で分割し validate_plan で検査する。結果は組を配列に変えて返す","estimate なら ngram_index_plan.estimate_index_bytes を呼ぶ"],"引数":{"params":"plan のとき {\"mode\": \"plan\", \"total_bytes\", \"shard_limit_bytes\"}。estimate のとき {\"mode\": \"estimate\", \"n_entries\", \"bytes_per_entry\", \"overhead_ratio\"}"},"戻り値":"plan のとき {\"plan\": [[開始, 終了], ...], \"problems\": 問題の説明の list}、estimate のとき {\"bytes\": int}","エラー":"params が dict でなければ TypeError。mode の欠落・未知の mode・鍵の欠落は ValueError（日本語）。値の範囲外は ngram_index_plan が送出する例外を伝える"}
def run_ngram_plan(params: dict) -> dict:
    # 規格の入口。dict 以外は受けない
    if not isinstance(params, dict):
        raise TypeError("params は dict にしてください")
    if "mode" not in params:
        raise ValueError("'mode' がありません")
    mode = params["mode"]
    if mode == "plan":
        _require_keys(params, ("total_bytes", "shard_limit_bytes"))
        # 検証は組のままの計画に対して行い、出力だけ配列に変える
        plan = ngram_index_plan.plan_shards(params["total_bytes"], params["shard_limit_bytes"])
        problems = ngram_index_plan.validate_plan(plan)
        return {"plan": [[start, end] for start, end in plan], "problems": problems}
    if mode == "estimate":
        _require_keys(params, ("n_entries", "bytes_per_entry", "overhead_ratio"))
        bytes_ = ngram_index_plan.estimate_index_bytes(
            params["n_entries"],
            params["bytes_per_entry"],
            params["overhead_ratio"],
        )
        return {"bytes": bytes_}
    raise ValueError("'mode' は \"plan\" か \"estimate\" で指定してください")


# 学習画面の操作の登録表（操作名 → 実行関数）。登録は呼び出し側が行う
OPS = {
    "utility_bench_summary": run_bench_summary,
    "utility_iter_budget": run_iter_budget,
    "utility_ngram_plan": run_ngram_plan,
}
