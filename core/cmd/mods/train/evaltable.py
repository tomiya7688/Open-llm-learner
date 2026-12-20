# 評価の表: 同じテキストのデータで複数の成果物（n-gram と神経の言語モデル）を評価し、困惑度の低い順に並べる。
# {"責務":{"evaltable":"成果物の種類を見分け、同じデータで困惑度を測り、表（困惑度の昇順）にまとめる"},
#  "処理":["成果物のフォルダから種類（ngram・neural）を決める","種類ごとの評価を呼ぶ","困惑度の昇順に並べて表を返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ"}}
import json
import math
import os


# {"責務":{"kind_of":"成果物のフォルダが n-gram か神経の言語モデルかを、置かれたファイルで見分ける"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"kind":"ngram か neural"},
#  "エラー":"どちらにも当たらない時は ValueError"}
def kind_of(model_dir):
    if os.path.exists(os.path.join(model_dir, "ngram.json")):
        return "ngram"
    if os.path.exists(os.path.join(model_dir, "ssm.json")):
        return "ssm"
    cfg_path = os.path.join(model_dir, "config.json")
    if os.path.exists(cfg_path):
        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)
        if cfg.get("format") == "open-llm-learner.img2txt":
            return "img2txt"
        if cfg.get("arch") in ("transformer", "lstm", "gru", "llama", "hybrid", "hyena"):
            return "neural"
    raise ValueError(f"言語モデルの成果物ではありません: {model_dir}")


# {"責務":{"build_table":"評価の結果の一覧を困惑度の昇順の表にする（同じ困惑度なら model_dir の順）"},
#  "引数":{"rows":"{model_dir, kind, perplexity, bytes} の一覧"},"戻り値":{"rows":"並べ替えた一覧","best":"最も低い困惑度の model_dir"},
#  "エラー":"空の一覧は ValueError"}
def build_table(rows):
    if not rows:
        raise ValueError("評価する成果物が一つもありません")
    ordered = sorted(rows, key=lambda r: (r["perplexity"], r["model_dir"]))
    return {"rows": ordered, "best": ordered[0]["model_dir"]}


# {"責務":{"evaluate_all":"同じテキストのデータで、各成果物の困惑度を測って表にまとめる（op: eval_table）"},
#  "処理":["データの存在を確かめる","成果物ごとに種類を見分けて評価する（n-gram は ngram_evaluate、神経は evaluate と同じ規則）","表にまとめる"],
#  "引数":{"req":"dataset（生のテキストのファイル）と model_dirs（1 件以上の成果物のフォルダ）"},
#  "戻り値":{"rows":"困惑度の昇順の表","best":"最も低い困惑度の成果物"},
#  "エラー":"データ・成果物の誤りや評価の失敗は ValueError"}
def evaluate_all(req, ngram_evaluate, neural_evaluate, ssm_evaluate=None, img2txt_evaluate=None):
    dataset = req.get("dataset")
    image_dataset = req.get("image_dataset")
    model_dirs = req.get("model_dirs")
    if not isinstance(dataset, str) or not os.path.isfile(dataset):
        raise ValueError("dataset は存在するファイルのパスにしてください")
    if not isinstance(model_dirs, list) or not model_dirs or not all(isinstance(m, str) for m in model_dirs):
        raise ValueError("model_dirs は 1 件以上のフォルダのパスの配列にしてください")
    rows = []
    for md in model_dirs:
        kind = kind_of(md)
        if kind == "img2txt":
            # 画像と説明文の成果物は、画像と説明文のデータ（image_dataset）で評価する
            if img2txt_evaluate is None:
                raise ValueError("img2txt の評価が渡されていません")
            if not isinstance(image_dataset, str) or not os.path.isfile(image_dataset):
                raise ValueError("img2txt の成果物には image_dataset（画像と説明文のファイル）が必要です")
            res = img2txt_evaluate({"model_dir": md, "dataset": image_dataset})
            with open(image_dataset, encoding="utf-8") as f:
                n = sum(len(r["text"].encode("utf-8")) for r in json.load(f) if isinstance(r, dict) and isinstance(r.get("text"), str))
            ppl, unit = res["perplexity"], "byte"
        elif kind == "ngram":
            res = ngram_evaluate({"model_dir": md, "dataset": dataset})
            ppl, n, unit = res["perplexity"], res["bytes"], "byte"
        elif kind == "ssm":
            if ssm_evaluate is None:
                raise ValueError("SSM の評価が渡されていません")
            res = ssm_evaluate({"model_dir": md, "dataset": dataset})
            ppl, n, unit = res["perplexity"], res["chars"], "char"
        else:
            res = neural_evaluate({"model_dir": md, "dataset": dataset, "device": req.get("device", "auto")})
            ppl, n, unit = res["perplexity"], res["bytes"], "byte"
        if not math.isfinite(ppl):
            raise ValueError(f"困惑度が有限ではありません: {md}")
        rows.append({"model_dir": md, "kind": kind, "perplexity": ppl, "bytes": n, "unit": unit})
    return build_table(rows)


# {"責務":{"build_match_table":"完全一致の率の表（高い順。同じ率なら label の順）を作る。困惑度を測れない外部ランタイムとの比較に使う（U199）"},
#  "引数":{"rows":"{label, kind, passed, total} の一覧"},
#  "戻り値":{"rows":"率を付けて並べ替えた一覧（exact_match は passed / total）","best":"最も率の高い label"},
#  "エラー":"空の一覧や total が 0 の行は ValueError"}
def build_match_table(rows):
    if not rows:
        raise ValueError("評価する成果物が一つもありません")
    out = []
    for r in rows:
        total = r.get("total")
        passed = r.get("passed")
        label = r.get("label")
        if not isinstance(label, str) or not label:
            raise ValueError("label は空でない文字列にしてください")
        if not _is_int(total) or total <= 0 or not _is_int(passed) or not 0 <= passed <= total:
            raise ValueError("passed と total は 0 ≤ passed ≤ total、total は 1 以上にしてください")
        out.append({"label": label, "kind": r.get("kind", "external"), "passed": passed,
                    "total": total, "exact_match": passed / total})
    ordered = sorted(out, key=lambda r: (-r["exact_match"], r["label"]))
    return {"rows": ordered, "best": ordered[0]["label"]}


# {"責務":{"_is_int":"真偽値を除いた整数かを調べる（True を 1 として数えないため）"},
#  "引数":{"v":"調べる値"},"戻り値":"整数なら True"}
def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


# {"責務":{"openai_compat_eval":"ループバックの OpenAI 互換の接続先から一文の応答を得て、期待の続きとの一致を build_match_table に渡せる評価行として記録する（U347）"},
#  "処理":["接続先と入力を検査する（ループバック以外は ChatClient が ValueError で拒否する）","一文を送って応答の本文を得る","本文の前後の空白を除いて expect と完全一致を比べる","一致なら passed=1、不一致なら passed=0 の一行にする"],
#  "引数":{"base_url":"接続先（ループバックの http のみ）","model":"モデル名","prompt":"送る一文","expect":"期待する続き（文字列）","label":"評価行の名前（省略時は model）","seed":"整数（既定 0）","max_tokens":"1〜4096（既定 64）","timeout":"秒"},
#  "戻り値":{"row":"{label, kind: external, prompt, expect, got, match, passed, total: 1} の辞書（build_match_table にそのまま渡せる）"},
#  "副作用":{"通信":"ループバックへの HTTP POST のみ"},
#  "エラー":"ループバック以外・形の誤りは ValueError、接続できない・応答の形が違う時は RuntimeUnavailable・RuntimeFault"}
def openai_compat_eval(base_url, model, prompt, expect, label=None, seed=0, max_tokens=64, timeout=30.0):
    import openai_client  # 通信部分は必要な時だけ読む

    if not isinstance(expect, str):
        raise ValueError("expect は文字列にしてください")
    name = label if label is not None else model
    if not isinstance(name, str) or not name:
        raise ValueError("label か model を空でない文字列にしてください")
    # ループバック以外はここで ValueError になり、通信は起きない
    client = openai_client.ChatClient(base_url, timeout=timeout)
    got = client.chat(model, prompt, max_tokens=max_tokens, seed=seed)
    match = got.strip() == expect.strip()
    return {"label": name, "kind": "external", "prompt": prompt, "expect": expect, "got": got,
            "match": match, "passed": 1 if match else 0, "total": 1}
