# 評価のまとめ実行（ベンチマーク・スイート）。固定の文章の損失と、生成の再現率・一致率を一つの報告にまとめ、閾値で合否を出す。
# {"責務":{"module":"bench_table と generation_agreement を順に実行し、閾値との比較で合否を一つの報告にまとめる"},
#  "処理":["閾値の検査（値の範囲・型）","bench_table を実行して困惑度を取る","generation_agreement を実行して再現率と一致率を取る","閾値と比べて合否と理由を返す"],
#  "引数":{"req":"model_dir・dataset・prompts・max_new_tokens・device・expected・thresholds（省略可）"},
#  "戻り値":{"pass":"全ての閾値を満たせば true","checks":"項目ごとの値・閾値・合否","bench":"bench_table の結果","agreement":"generation_agreement の結果"},
#  "副作用":{"ファイル":"読み取りのみ（成果物と文章・文頭のファイル）"},
#  "エラー":"閾値の形が不正・必要な入力が無い時は InputError（trainer 側の型）"}
import benchtable
import trainer

# 閾値の既定値。使う人が thresholds で上書きできる。
DEFAULT_THRESHOLDS = {"max_perplexity": None, "min_reproducible_rate": 1.0, "min_expected_match_rate": None}
KEYS = set(DEFAULT_THRESHOLDS)


def check_thresholds(raw):
    # {"責務":{"check_thresholds":"閾値の辞書を検査し、既定値に上書きした辞書を返す"},
    #  "処理":["未知の項目を拒否する","値を数（有限）か null に限る","割合は 0 から 1 の範囲に限る"],
    #  "引数":{"raw":"利用者の閾値（無ければ None）"},"戻り値":"既定値に上書きした閾値の辞書",
    #  "エラー":"未知の項目・型の誤り・範囲外は trainer.InputError"}
    out = dict(DEFAULT_THRESHOLDS)
    if raw is None:
        return out
    if not isinstance(raw, dict):
        raise trainer.InputError("thresholds はオブジェクトで指定してください")
    unknown = set(raw) - KEYS
    if unknown:
        raise trainer.InputError(f"未知の閾値があります: {sorted(unknown)}")
    for key, val in raw.items():
        if val is None:
            out[key] = None
            continue
        if isinstance(val, bool) or not isinstance(val, (int, float)) or val != val or val in (float("inf"), float("-inf")):
            raise trainer.InputError(f"{key} は有限な数か null で指定してください")
        if key == "max_perplexity":
            if val <= 0:
                raise trainer.InputError("max_perplexity は正の数で指定してください")
        elif not (0 <= val <= 1):
            raise trainer.InputError(f"{key} は 0 から 1 の割合で指定してください")
        out[key] = float(val)
    return out


def benchmark_suite(req):
    # {"責務":{"benchmark_suite":"固定の文章と文頭で評価し、閾値との比較で合否を返す"},
    #  "処理":["閾値を検査する","bench_table で困惑度を取る","generation_agreement で再現率と一致率を取る","閾値ごとに合否を出し、全体の合否を決める"],
    #  "引数":{"req":"benchmark_suite の要求（model_dir・dataset・prompts・max_new_tokens・expected・thresholds）"},
    #  "戻り値":"pass・checks・bench・agreement を含む辞書","副作用":"読み取りのみ",
    #  "エラー":"入力の誤りは trainer.InputError"}
    thresholds = check_thresholds(req.get("thresholds"))
    checks = []
    bench = benchtable.bench_table(req)
    if thresholds["max_perplexity"] is not None:
        ppl = bench["perplexity"]
        checks.append({"name": "perplexity", "value": ppl, "limit": thresholds["max_perplexity"],
                       "pass": ppl <= thresholds["max_perplexity"]})
    agree = benchtable.generation_agreement(req)
    rr = agree["reproducible_rate"]
    checks.append({"name": "reproducible_rate", "value": rr, "limit": thresholds["min_reproducible_rate"],
                   "pass": rr >= thresholds["min_reproducible_rate"]})
    if thresholds["min_expected_match_rate"] is not None:
        if "expected_match_rate" not in agree:
            raise trainer.InputError("expected が無いので、期待の一致率の閾値は使えません")
        em = agree["expected_match_rate"]
        checks.append({"name": "expected_match_rate", "value": em, "limit": thresholds["min_expected_match_rate"],
                       "pass": em >= thresholds["min_expected_match_rate"]})
    return {"pass": all(c["pass"] for c in checks), "checks": checks, "bench": bench, "agreement": agree}

