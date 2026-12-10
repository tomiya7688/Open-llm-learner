# 推論の高速化の計測と、int8 の動的量子化（CPU の推論）。成果物ごとに、速さと出力のずれを同じ条件で測る。
# {"責務":{"module":"int8 の動的量子化、再計算・キャッシュ・int8 の速さの比較、出力の一致の確認"}}
import time

import torch
import torch.nn as nn

import trainer


# {"責務":{"quantize_int8":"Transformer の全結合を int8 の動的量子化にした複製を返す（元のモデルは変えない）"},
#  "処理":["元のモデルを複製する","全結合の層を int8 の動的量子化に置き換える（CPU の推論用）"],
#  "引数":{"model":"学習済みの TransformerLM（評価の状態）"},
#  "戻り値":"int8 の動的量子化をしたモデル",
#  "副作用":"なし（元のモデルは変えない）",
#  "補足":["学習には使わない。出力は少しずれるため、ずれの大きさを bench で測る"]}
def quantize_int8(model):
    import copy
    q = copy.deepcopy(model).eval()
    return torch.ao.quantization.quantize_dynamic(q, {nn.Linear}, dtype=torch.qint8)


# {"責務":{"_recompute_time":"文脈を毎回計算し直す生成の時間を測る"},"引数":{"model":"モデル","ids":"開始の語彙","n":"生成する数"},"戻り値":"秒"}
def _timed(fn):
    t = time.perf_counter()
    out = fn()
    return time.perf_counter() - t, out


# {"責務":{"bench":"同じモデルで、再計算・キャッシュ・int8 の生成の時間と、出力の一致を測る（op: inference_speed）"},
#  "処理":["成果物を読み、開始の列を作る","再計算、キャッシュ、int8＋キャッシュの三つの生成を同じ seed で行う","時間と、トップ 1 の一致の割合を返す"],
#  "引数":{"req":"model_dir・prompt_len（既定 32）・new_tokens（既定 64）"},
#  "戻り値":{"recompute_sec":"再計算の秒","cache_sec":"キャッシュの秒","int8_cache_sec":"int8＋キャッシュの秒","top1_agreement":"キャッシュとの一致の割合"},
#  "エラー":"成果物が無い・文脈の長さを超える入力は入力の誤り"}
def bench(req):
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str) or not model_dir:
        raise trainer.InputError("model_dir を指定してください")
    model, cfg, _ = trainer.load_model(model_dir, torch.device("cpu"))
    n_new = req.get("new_tokens", 64)
    n_prompt = req.get("prompt_len", 32)
    if not trainer.is_int(n_new) or not trainer.is_int(n_prompt) or n_new < 1 or n_prompt < 1 \
            or n_prompt + n_new > cfg["context"]:
        raise trainer.InputError("prompt_len と new_tokens は 1 以上で、合わせて文脈の長さ以下にしてください")
    if not isinstance(model, trainer.TransformerLM):
        raise trainer.InputError("高速化の計測は Transformer の成果物だけです")
    vocab = trainer.VOCAB + cfg.get("vocab_merges", 0)
    prompt = [(i * 7 + 3) % vocab for i in range(n_prompt)]

    class Plain(nn.Module):
        # {"責務":{"forward":"キャッシュを使わない再計算の経路として、同じモデルを呼ぶ"}}
        def __init__(self, inner):
            super().__init__()
            self.inner = inner

        def forward(self, x):
            return self.inner(x)

    def gen(mod):
        return list(trainer._sample_ids(mod, prompt, cfg["context"], n_new, 0,
                                        torch.Generator().manual_seed(0), torch.device("cpu")))

    with torch.no_grad():
        t_re, out_re = _timed(lambda: gen(Plain(model)))
        t_kv, out_kv = _timed(lambda: gen(model))
        q = quantize_int8(model)
        t_q, out_q = _timed(lambda: gen(q))
    agree = sum(a == b for a, b in zip(out_kv, out_q)) / max(1, len(out_kv))
    result = {"recompute_sec": round(t_re, 3), "cache_sec": round(t_kv, 3),
              "int8_cache_sec": round(t_q, 3), "top1_agreement": round(agree, 3),
              "same_as_recompute": out_re == out_kv, "new_tokens": n_new, "prompt_len": n_prompt}
    if req.get("record"):  # 計測の結果を成果物の profile.json に残す（U303）
        import json
        import os
        with open(os.path.join(model_dir, "profile.json"), "w", encoding="utf-8") as f:
            json.dump({"format": "open-llm-learner.profile", "format_version": 1, **result}, f,
                      ensure_ascii=False, indent=2)
    return result


# {"責務":{"compile_check":"Transformer の順伝播を torch.compile でまとめ、結果が通常の実行と一致することと、初回のコンパイル時間を返す（op: compile_check）"},
#  "処理":["成果物を読み、入力の列を作る","通常の実行の結果を取る","torch.compile した順伝播の結果と比べ、最大の差と初回の時間を返す"],
#  "引数":{"req":"model_dir・length（既定 16）"},
#  "戻り値":{"compile_first_sec":"初回（コンパイルを含む）の秒","max_abs_diff":"通常の実行との最大の差","same":"差が 1e-4 以下か"},
#  "エラー":{"InputError":"成果物が無い・長さが文脈を超える時。コンパイルできない環境では compiled=false と理由を返す"}}
def compile_check(req):
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str) or not model_dir:
        raise trainer.InputError("model_dir を指定してください")
    model, cfg, _ = trainer.load_model(model_dir, torch.device("cpu"))
    if not isinstance(model, trainer.TransformerLM):
        raise trainer.InputError("compile の確認は Transformer の成果物だけです")
    length = req.get("length", 16)
    if not trainer.is_int(length) or not 1 <= length <= cfg["context"]:
        raise trainer.InputError("length は 1 から文脈の長さまでの整数にしてください")
    vocab = trainer.VOCAB + cfg.get("vocab_merges", 0)
    x = torch.tensor([[(i * 5 + 1) % vocab for i in range(length)]], dtype=torch.long)
    model.eval()
    with torch.no_grad():
        ref = model(x)
        try:
            compiled = torch.compile(model)
            t = time.perf_counter()
            out = compiled(x)
            first = time.perf_counter() - t
        except Exception as exc:  # コンパイルできない環境では、失敗を理由つきで返す（通常の実行は使える）
            return {"compiled": False, "reason": f"{type(exc).__name__}", "same": None}
    diff = float((out - ref).abs().max())
    return {"compiled": True, "compile_first_sec": round(first, 3), "max_abs_diff": diff, "same": diff <= 1e-4}
