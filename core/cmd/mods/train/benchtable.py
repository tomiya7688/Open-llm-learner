# 評価の固定表（U315）。固定の文章（学習に入れていないもの）で、成果物の困惑度を測る。
# 同じ成果物と同じ文章なら、同じ値が出ることを記録（文章の sha256）で確かめられるようにする。
# {"責務":{"module":"固定の文章で成果物の損失と困惑度を測り、文章の sha256 と一緒に返す。バイトの語彙の成果物だけを扱う"}}
import hashlib
import math

import torch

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
