# 評価の固定表（U315）。固定の文章（学習に入れていないもの）で、成果物の困惑度を測る。
# 同じ成果物と同じ文章なら、同じ値が出ることを記録（文章の sha256）で確かめられるようにする。
# {"責務":{"module":"固定の文章で成果物の損失と困惑度を測り、文章の sha256 と一緒に返す。バイトの語彙の成果物だけを扱う"}}
import hashlib
import math
import time

import torch

import openai_client
import strata_judge
import trainer


def bench_table(req):
    # {"責務":{"bench_table":"固定の文章で、成果物の平均損失・困惑度・文章の sha256 を返す"},
    #  "処理":["文章を読み、sha256 を取る","成果物を読み（バイトの語彙だけ）、文脈の長さで検証の損失を測る","困惑度（損失の指数）を付けて返す"],
    #  "引数":{"req":"model_dir（成果物）・dataset（固定の文章のファイル）・device（省略時は auto）"},
    #  "戻り値":{"loss":"平均の損失（自然対数）","perplexity":"困惑度","count":"予測に使った文字の数","dataset_sha256":"文章の sha256"},
    #  "エラー":"文章が無い・短い・成果物が語彙 256 でない時は INVALID_INPUT"}
    model_dir = trainer.need_str(req, "model_dir")
    dataset = trainer.need_str(req, "dataset")
    raw = trainer.read_dataset_bytes(dataset)
    digest = hashlib.sha256(raw).hexdigest()
    device = trainer.pick_device(req.get("device", "auto"))
    model, cfg, _merges = trainer.load_model(model_dir, device)
    if cfg.get("vocab_size", 256) != 256 or cfg.get("tokenizer", "bytes") != "bytes":
        trainer.fail("評価の固定表は、バイトの語彙の成果物だけに使えます")
    tokens = torch.tensor(list(raw), dtype=torch.long)
    loss, count = trainer.evaluate_loss_counted(model, tokens, cfg["context"], 8, device)
    return {"loss": loss, "perplexity": math.exp(loss), "count": count, "dataset_sha256": digest}


def generation_agreement(req):
    # {"責務":{"generation_agreement":"固定の文頭ごとに温度 0 で二回生成し、同じ続きになった割合（再現率）を返す。期待の続きが与えられれば、それとの一致率も返す"},
    #  "処理":["文頭の一覧を読み、各文頭を温度 0 で二回生成する","二回の続きが同じなら再現、期待の続きと同じなら一致として数える","割合を計算して返す"],
    #  "引数":{"req":"model_dir・prompts（文頭の一覧）・max_new_tokens・device・expected（省略可。文頭と同じ順の期待の続き）"},
    #  "戻り値":{"cases":"件数","reproducible_rate":"再現率（0〜1）","expected_match_rate":"期待との一致率（expected がある時だけ）"},
    #  "エラー":"文頭が空の一覧・期待の件数が合わない・型が違う時は INVALID_INPUT"}
    prompts = req.get("prompts")
    if not isinstance(prompts, list) or not prompts or not all(isinstance(p, str) and p for p in prompts):
        trainer.fail("prompts は 1 つ以上の空でない文字列の配列にしてください")
    expected = req.get("expected")
    if expected is not None and (not isinstance(expected, list) or len(expected) != len(prompts)
                                 or not all(isinstance(e, str) for e in expected)):
        trainer.fail("expected は prompts と同じ数の文字列の配列にしてください")
    max_new = req.get("max_new_tokens", 16)
    base = {"model_dir": trainer.need_str(req, "model_dir"), "temperature": 0, "max_new_tokens": max_new,
            "device": req.get("device", "cpu")}
    reproduced, matched = 0, 0
    for i, prompt in enumerate(prompts):
        first = trainer.generate(dict(base, prompt=prompt))["continuation"]
        second = trainer.generate(dict(base, prompt=prompt))["continuation"]
        if first == second:
            reproduced += 1
        if expected is not None and first == expected[i]:
            matched += 1
    out = {"cases": len(prompts), "reproducible_rate": reproduced / len(prompts)}
    if expected is not None:
        out["expected_match_rate"] = matched / len(prompts)
    return out


# 外部ランタイムの行で、値が測れなかった印（None）。表示側（benchcompare）が「未測定」にする。
def _rate(count, total):
    # {"責務":{"_rate":"件数÷総数の割合を返す。総数が 0 なら None（値を作らない）"},"引数":{"count":"件数","total":"総数"},"戻り値":"0〜1 の割合または None"}
    return count / total if total else None


def _unmeasured_row(runtime, label, error):
    # {"責務":{"_unmeasured_row":"接続できない等で何も測れなかった行を作る（値はすべて None）"},
    #  "引数":{"runtime":"openai_compat か strata","label":"行の名前","error":"失敗の説明"},"戻り値":"行の辞書（measured は false）"}
    return {"runtime": runtime, "label": label, "measured": False, "loss": None, "loss_kind": "mismatch_rate",
            "reproducible_rate": None, "expected_match_rate": None, "seconds": None, "cases": 0, "error": error}


def openai_bench_row(req, client=None):
    # {"責務":{"openai_bench_row":"OpenAI 互換ランタイムを、評価表と同じ規則（損失・再現率）で測り、表の一行にする"},
    #  "処理":["prompts を検査する","各文頭を seed 固定・温度 0 で二回送り、同じ本文なら再現として数える","expected があれば、一回目の本文との不一致の割合を損失にする","接続の失敗は未測定の行にして返す（例外にしない）"],
    #  "引数":{"req":"base_url・model・prompts・expected（省略可・同じ順）・seed・max_tokens・label（省略時は model）","client":"試験用の ChatClient（省略可）"},
    #  "戻り値":{"runtime":"openai_compat","loss":"不一致率（expected が無ければ None）","loss_kind":"mismatch_rate（バイトの交差エントロピーではない）","reproducible_rate":"再現率","expected_match_rate":"一致率","seconds":"一件あたりの平均秒数","measured":"測れたか"},
    #  "エラー":"入力の形の誤りは ValueError。接続の失敗は行の error に入れる"}
    prompts = req.get("prompts")
    if not isinstance(prompts, list) or not prompts or not all(isinstance(p, str) and p for p in prompts):
        raise ValueError("prompts は 1 つ以上の空でない文字列の配列にしてください")
    expected = req.get("expected")
    if expected is not None and (not isinstance(expected, list) or len(expected) != len(prompts)
                                 or not all(isinstance(e, str) for e in expected)):
        raise ValueError("expected は prompts と同じ数の文字列の配列にしてください")
    model = req.get("model")
    label = req.get("label") or model
    if not isinstance(label, str) or not label:
        raise ValueError("label か model を空でない文字列にしてください")
    if client is None:
        client = openai_client.ChatClient(req.get("base_url"), timeout=float(req.get("timeout", 30)))
    max_tokens, seed = req.get("max_tokens", 16), req.get("seed", 0)
    reproduced, matched, spent = 0, 0, 0.0
    try:
        for i, prompt in enumerate(prompts):
            t0 = time.monotonic()
            first = client.chat_full(model, prompt, max_tokens, seed)["text"]
            spent += time.monotonic() - t0
            second = client.chat_full(model, prompt, max_tokens, seed)["text"]
            reproduced += first == second
            if expected is not None:
                matched += first == expected[i]
    except (openai_client.RuntimeUnavailable, openai_client.RuntimeFault) as exc:
        return _unmeasured_row("openai_compat", label, str(exc))
    n = len(prompts)
    match = _rate(matched, n) if expected is not None else None
    return {"runtime": "openai_compat", "label": label, "measured": True,
            "loss": None if match is None else 1.0 - match, "loss_kind": "mismatch_rate",
            "reproducible_rate": reproduced / n, "expected_match_rate": match,
            "seconds": round(spent / n, 3), "cases": n, "error": None}


def strata_bench_row(req, client=None):
    # {"責務":{"strata_bench_row":"Strata の判断を、評価表と同じ規則（損失・再現率）で測り、表の一行にする"},
    #  "処理":["cases を検査し、expect のラベルの一覧を候補にする","各文を strata_judge_timed で二回判断し、同じラベルなら再現として数える","expect との不一致の割合を損失にし、測れた秒数の平均を載せる","一件も測れなければ未測定の行にする"],
    #  "引数":{"req":"cases（text と expect の配列）・labels（候補・2 件以上）・base_url・timeout・label（省略時は strata）","client":"試験用（省略可）"},
    #  "戻り値":"openai_bench_row と同じ形（runtime は strata）","エラー":"入力の形の誤りは ValueError。接続の失敗は未測定の行にする"}
    cases, labels = req.get("cases"), req.get("labels")
    if not isinstance(cases, list) or not cases or not all(
            isinstance(c, dict) and isinstance(c.get("text"), str) and isinstance(c.get("expect"), str) for c in cases):
        raise ValueError("cases は text と expect を持つ辞書の配列にしてください")
    label = req.get("label") or "strata"
    judge_req = {"labels": labels, "base_url": req.get("base_url"), "timeout": req.get("timeout", 30)}
    reproduced, correct, measured, secs = 0, 0, 0, []
    for c in cases:
        a = strata_judge.strata_judge_timed(dict(judge_req, text=c["text"]), client=client)
        if not a["measured"]:
            continue
        b = strata_judge.strata_judge_timed(dict(judge_req, text=c["text"]), client=client)
        measured += 1
        secs.append(a["seconds"])
        reproduced += b["measured"] and a["label"] == b["label"]
        correct += a["label"] == c["expect"]
    if not measured:
        return _unmeasured_row("strata", label, "Strata に接続できませんでした")
    return {"runtime": "strata", "label": label, "measured": True, "loss": 1.0 - correct / measured,
            "loss_kind": "mismatch_rate", "reproducible_rate": reproduced / measured,
            "expected_match_rate": correct / measured, "seconds": round(sum(secs) / len(secs), 3),
            "cases": measured, "error": None}
