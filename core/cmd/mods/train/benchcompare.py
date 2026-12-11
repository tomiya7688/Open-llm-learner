# 評価の比較表（compare_benchmarks）。同じ固定の文章で複数の成果物の困惑度を測り、低い順に並べて最良の一つを示す。
# {"責務":{"module":"複数のバイトの成果物に bench_table を順に実行し、困惑度の低い順の比較表と最良の成果物を返す"},
#  "処理":["model_dirs と dataset の形を検査する","成果物ごとに bench_table を実行する","困惑度の昇順（同点は入力の順）に並べ、先頭を最良とする"],
#  "引数":{"req":"model_dirs（文字列の配列・1 から 8 件・重複なし）・dataset（固定の文章のファイル）・device（省略可）"},
#  "戻り値":{"best":"困惑度が最も低い成果物のフォルダ","rows":"成果物ごとの model_dir・perplexity・loss・count・dataset_sha256 の配列（困惑度の昇順）"},
#  "副作用":{"ファイル":"読み取りのみ（成果物と文章のファイル）"},
#  "エラー":"model_dirs の形が不正・重複・件数超過、または成果物の評価が失敗した時は trainer.InputError（失敗した model_dir の名前を含む）"}
import benchtable
import trainer

# 一度に比べられる成果物の上限。
MAX_MODELS = 8


def check_model_dirs(raw):
    # {"責務":{"check_model_dirs":"model_dirs の形・件数・重複を検査する"},
    #  "処理":["配列であり、空でないことを確かめる","件数が上限以下であることを確かめる","各要素が空でない文字列で、重複が無いことを確かめる"],
    #  "引数":{"raw":"利用者の model_dirs"},"戻り値":"検査を通った model_dirs の配列",
    #  "エラー":"形が違う・空・件数超過・重複がある時は trainer.InputError"}
    if not isinstance(raw, list) or not raw:
        raise trainer.InputError("model_dirs は 1 つ以上の文字列の配列で指定してください")
    if len(raw) > MAX_MODELS:
        raise trainer.InputError(f"model_dirs は {MAX_MODELS} 件以下にしてください")
    if not all(isinstance(d, str) and d for d in raw):
        raise trainer.InputError("model_dirs の各要素は空でない文字列で指定してください")
    if len(set(raw)) != len(raw):
        raise trainer.InputError("model_dirs に同じフォルダが重複しています")
    return list(raw)


def compare_benchmarks(req):
    # {"責務":{"compare_benchmarks":"同じ固定の文章で複数の成果物を測り、困惑度の昇順の比較表と最良の成果物を返す"},
    #  "処理":["model_dirs を検査する","成果物ごとに bench_table を実行し、失敗は成果物の名前を付けて伝える","困惑度の昇順に安定ソートし、先頭を最良とする"],
    #  "引数":{"req":"model_dirs・dataset・device（省略可）"},
    #  "戻り値":{"best":"最良の model_dir","rows":"比較表の行の配列"},
    #  "副作用":"読み取りのみ",
    #  "エラー":"入力の誤りや評価の失敗は trainer.InputError"}
    model_dirs = check_model_dirs(req.get("model_dirs"))
    rows = []
    for model_dir in model_dirs:
        # 成果物ごとに同じ文章・同じ装置で測る。失敗した成果物の名前を付けて伝える
        bench_req = {"model_dir": model_dir, "dataset": req.get("dataset")}
        if "device" in req:
            bench_req["device"] = req["device"]
        try:
            res = benchtable.bench_table(bench_req)
        except trainer.InputError as e:
            raise trainer.InputError(f"{model_dir} の評価に失敗しました: {e}") from e
        rows.append({"model_dir": model_dir, "perplexity": res["perplexity"], "loss": res["loss"],
                     "count": res["count"], "dataset_sha256": res["dataset_sha256"]})
    # sorted は安定ソートなので、同点は入力の順のまま並ぶ
    rows = sorted(rows, key=lambda r: r["perplexity"])
    return {"best": rows[0]["model_dir"], "rows": rows}


# 計測が無い値の表示。値を作らず、この文字列にする。
UNMEASURED = "未測定"
RUNTIME_COLUMNS = ("loss", "reproducible_rate", "expected_match_rate", "seconds")


def format_runtime_row(row):
    # {"責務":{"format_runtime_row":"ランタイムの行を表示用の行にする。None・非数・測れていない行の値は「未測定」にする"},
    #  "引数":{"row":"benchtable の openai_bench_row か strata_bench_row の行"},
    #  "戻り値":"runtime・label・loss_kind・各列（数値または 未測定）・measured の辞書"}
    ok = bool(row.get("measured"))
    out = {"runtime": row.get("runtime"), "label": row.get("label"), "loss_kind": row.get("loss_kind"), "measured": ok}
    for col in RUNTIME_COLUMNS:
        v = row.get(col)
        good = ok and isinstance(v, (int, float)) and not isinstance(v, bool) and v == v
        out[col] = v if good else UNMEASURED
    return out


def compare_runtimes(req):
    # {"責務":{"compare_runtimes":"Strata と OpenAI 互換の計測を、同じ列の一つの表に並べる（測れていない値は 未測定）"},
    #  "処理":["openai（OpenAI 互換の入力）と strata（Strata の入力）を読み、指定された方だけ測る","それぞれ benchtable の行にする","format_runtime_row で表示用にし、損失が数値の行を昇順、未測定の行を後ろに置く"],
    #  "引数":{"req":"openai・strata（どちらも省略可。少なくとも一つ）・client_openai・client_strata（試験用・省略可）"},
    #  "戻り値":{"rows":"表示用の行の配列","columns":"列の名前"},"副作用":"ループバックへの通信のみ",
    #  "エラー":"両方が無い・入力の形の誤りは trainer.InputError"}
    jobs = []
    if req.get("openai") is not None:
        jobs.append((benchtable.openai_bench_row, req["openai"], req.get("client_openai")))
    if req.get("strata") is not None:
        jobs.append((benchtable.strata_bench_row, req["strata"], req.get("client_strata")))
    if not jobs:
        raise trainer.InputError("openai か strata の少なくとも一つを指定してください")
    rows = []
    for fn, sub, client in jobs:
        try:
            rows.append(format_runtime_row(fn(sub, client=client)))
        except ValueError as e:
            raise trainer.InputError(f"ランタイムの入力が不正です: {e}") from e
    # 損失が数値の行を先に昇順、未測定は後ろ（安定ソート）
    rows.sort(key=lambda r: (r["loss"] == UNMEASURED, r["loss"] if r["loss"] != UNMEASURED else 0.0))
    return {"rows": rows, "columns": ["runtime", "label", "loss_kind", *RUNTIME_COLUMNS]}
