# 既存のオープンウェイト（Llama 系の Hugging Face の形式）を、この MOD の llama 構造の成果物に読み替える（U260）。
# 学習の出発点（init_model_dir）や推論に使えるように、config.json と model.pt を作る。
# {"責務":{"module":"HF の名前と重みを llama 構造に写し、RoPE の並びを直し、構造・語彙・形を検査してから成果物を書く"},
#  "処理":["config.json（hidden_size・層・頭・語彙）を読む","重みの名前を写し、形を検査する","q・k の行を RoPE の並びに直す","成果物の config.json と model.pt を書く"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"出力先のフォルダに config.json と model.pt を書く"}}
import json
import os

import torch

import trainer

# HF の名前 → この MOD の名前（層は {i} で置く）
HF_NAMES = [
    ("model.embed_tokens.weight", "tok.weight"),
    ("model.norm.weight", "norm.weight"),
    ("lm_head.weight", "head.weight"),
]
HF_LAYER_NAMES = [
    ("input_layernorm.weight", "attn_norm.weight"),
    ("self_attn.q_proj.weight", "q.weight"),
    ("self_attn.k_proj.weight", "k.weight"),
    ("self_attn.v_proj.weight", "v.weight"),
    ("self_attn.o_proj.weight", "o.weight"),
    ("post_attention_layernorm.weight", "ffn_norm.weight"),
    ("mlp.gate_proj.weight", "gate.weight"),
    ("mlp.up_proj.weight", "up.weight"),
    ("mlp.down_proj.weight", "down.weight"),
]


def rope_row_order(d, heads):
    # {"責務":{"rope_row_order":"HF の半分割（rotate_half）の行を、この MOD の隣り合う対（2i, 2i+1）の並びに並べ替える順番を返す"},
    #  "引数":{"d":"出力の次元","heads":"頭の数"},"戻り値":{"order":"行の番号の列（長さ d）"}}
    hd = d // heads
    order = []
    for h in range(heads):
        base = h * hd
        for i in range(hd // 2):
            # この MOD の (2i, 2i+1) は、HF の (i, i+hd/2) に当たる
            order += [base + i, base + i + hd // 2]
    return order


TOKENIZERS = ("bytes", "ids")  # 語彙の扱い: bytes はこの MOD のバイト語彙、ids は HF の語彙を ID のまま持つ（U283）


def check_config(hf, tokenizer="bytes"):
    # {"責務":{"check_config":"HF の設定を読み、この MOD の llama 構造で扱えるかを検査する"},
    #  "引数":{"hf":"HF の config.json の辞書","tokenizer":"bytes（既定）か ids（HF の語彙を ID のまま取り込む）"},"戻り値":{"dims":"（d, 層, 頭, 中間, 語彙）"},
    #  "エラー":{"InputError":"Llama 系でない・中間次元が 4d でない・語彙が合わない時"}}
    if hf.get("model_type") != "llama":
        raise trainer.InputError("Llama の形式（model_type が llama）だけ取り込めます")
    if hf.get("rope_scaling") not in (None, {}):
        raise trainer.InputError("RoPE の拡張（rope_scaling）付きの重みは取り込めません")
    d, heads = hf["hidden_size"], hf["num_attention_heads"]
    if d % heads or (d // heads) % 2:
        raise trainer.InputError("hidden_size は頭の数で割り切れ、頭の次元が偶数である必要があります")
    if hf["intermediate_size"] != 4 * d:
        raise trainer.InputError("中間次元（intermediate_size）は hidden_size の 4 倍である必要があります")
    if hf.get("num_key_value_heads", heads) != heads:
        raise trainer.InputError("グループ化された注意（GQA）の重みは取り込めません")
    vocab = hf["vocab_size"]
    if tokenizer not in TOKENIZERS:
        raise trainer.InputError("tokenizer は bytes か ids にしてください")
    if tokenizer == "ids":  # 語彙は HF のまま。ID の範囲だけ確かめる（文字列の入出力には使えない）
        if not isinstance(vocab, int) or isinstance(vocab, bool) or not 2 <= vocab <= 262144:
            raise trainer.InputError("ids の取り込みでは、語彙（vocab_size）は 2 から 262144 の整数にしてください")
    elif vocab != trainer.VOCAB:
        raise trainer.InputError(
            f"語彙が合いません（HF の {vocab} に対し、この MOD のバイト語彙は {trainer.VOCAB}）。"
            "HF の語彙のまま取り込むには tokenizer に ids を指定してください（文字列の入出力は未対応）")
    return d, hf["num_hidden_layers"], heads, hf["intermediate_size"], vocab


def hf_to_llama(hf_state, hf, tokenizer="bytes"):
    # {"責務":{"hf_to_llama":"HF の重みを、この MOD の llama の名前と並びに写す"},
    #  "引数":{"hf_state":"HF の重みの辞書","hf":"HF の設定","tokenizer":"bytes か ids"},"戻り値":{"state":"この MOD の重みの辞書"},
    #  "エラー":{"InputError":"必要な重みが無い・形が違う時"}}
    d, n_layer, heads, _, vocab = check_config(hf, tokenizer)
    pairs = list(HF_NAMES) + [(f"model.layers.{i}.{h}", f"blocks.{i}.{m}")
                              for i in range(n_layer) for h, m in HF_LAYER_NAMES]
    state = {}
    for src, dst in pairs:
        if src not in hf_state:
            raise trainer.InputError(f"HF の重みに {src} がありません")
        w = hf_state[src]
        if dst.startswith("blocks.") and dst.split(".")[2] in ("q", "k"):  # tok.weight の k と取り違えない
            # q・k の出力の行を、この MOD の RoPE の並びに直す
            w = w[rope_row_order(d, heads)]
        state[dst] = w
    expect = {"tok.weight": (vocab, d), "head.weight": (vocab, d)}
    for name, shape in expect.items():
        if tuple(state[name].shape) != shape:
            raise trainer.InputError(f"{name} の形が違います: {tuple(state[name].shape)}")
    return state


def import_open_weights(req):
    # {"責務":{"import_open_weights":"HF の Llama 系の成果物を読み、この MOD の llama 成果物（config.json・model.pt）を作る（op: import_open_weights）"},
    #  "処理":["HF の設定と重みを読む（safetensors か pytorch_model.bin）","重みを写して形を検査する","config.json と model.pt を書く"],
    #  "引数":{"req":"hf_dir（HF の成果物のフォルダ）・out_dir（出力先）・context（文脈長、既定 128）"},
    #  "戻り値":{"out_dir":"出力先","n_layer":"層の数","d_model":"次元"},
    #  "エラー":{"InputError":"構造・語彙・形が合わない、または重みの形式が読めない時"}}
    hf_dir, out_dir = trainer.need_str(req, "hf_dir"), trainer.need_str(req, "out_dir")
    tokenizer = req.get("tokenizer", "bytes")
    if tokenizer not in TOKENIZERS:  # 重みを読む前に、指定の誤りを先に知らせる（U300）
        raise trainer.InputError("tokenizer は bytes か ids にしてください")
    context = req.get("context", 128)
    if not isinstance(context, int) or isinstance(context, bool) or not 1 <= context <= 1024:
        raise trainer.InputError("context は 1 から 1024 の整数にしてください")
    cfg_path = os.path.join(hf_dir, "config.json")
    if not os.path.isfile(cfg_path):
        raise trainer.InputError("HF のフォルダに config.json がありません")
    with open(cfg_path, encoding="utf-8") as f:
        hf = json.load(f)
    check_config(hf, tokenizer)  # 設定の誤りは、重みを読む前に知らせる（U300）
    hf_state = _read_weights(hf_dir)
    state = hf_to_llama(hf_state, hf, tokenizer)
    d, n_layer, heads, _, vocab = check_config(hf, tokenizer)
    os.makedirs(out_dir, exist_ok=True)
    config = {"format": "open-llm-learner.language-model", "arch": "llama", "d_model": d, "n_layer": n_layer,
              "n_head": heads, "context": context, "vocab_size": vocab, "vocab_merges": 0,
              "pre_tokenizer": "none", "source": "open-weights-import", "tokenizer": tokenizer}
    with open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    torch.save(state, os.path.join(out_dir, "model.pt"))
    return {"out_dir": out_dir, "n_layer": n_layer, "d_model": d}


def _read_weights(hf_dir):
    # {"責務":{"_read_weights":"HF のフォルダから重みの辞書を読む（safetensors を優先）"},"引数":{"hf_dir":"フォルダ"},"戻り値":{"state":"重みの辞書"},"エラー":{"InputError":"重みのファイルが無い・読めない時"}}
    st = os.path.join(hf_dir, "model.safetensors")
    if os.path.isfile(st):
        from safetensors.torch import load_file
        return load_file(st)
    pt = os.path.join(hf_dir, "pytorch_model.bin")
    if os.path.isfile(pt):
        return torch.load(pt, map_location="cpu", weights_only=True)
    raise trainer.InputError("HF のフォルダに model.safetensors か pytorch_model.bin がありません")
