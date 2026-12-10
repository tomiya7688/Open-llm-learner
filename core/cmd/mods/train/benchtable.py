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
