# 純正Runtime 向けの int8 の保存（U269b）。2 次元の重みを行ごとの int8 と scale で保存し、読込みで fp32 に戻す。
# {"責務":{"module":"重みを int8（行ごとの scale）で保存し、fp32 に戻して読み、保存の大きさと戻した重みの誤差を記録する"}}
import json
import os

import torch

FORMAT = "open-llm-learner.int8"  # int8 の保存の形式名（quant.json の format）
RECORD = "quant.json"  # 保存の記録（大きさ・誤差）のファイル名
WEIGHTS = "model_int8.pt"  # int8 の重みのファイル名


def quantize_tensor(w):
    # {"責務":{"quantize_tensor":"2 次元の重みを行ごとに int8 にする"},"引数":{"w":"fp32 の 2 次元の重み"},"戻り値":{"q":"int8 の重み","scale":"行ごとの scale（fp32）"}}
    # 処理: 行ごとの最大の絶対値を 127 で割って scale にし、丸めて int8 にする（全部 0 の行は scale を 1 にする）
    amax = w.abs().amax(dim=1, keepdim=True)
    scale = torch.where(amax > 0, amax / 127.0, torch.ones_like(amax))
    q = torch.clamp(torch.round(w / scale), -127, 127).to(torch.int8)
    return q, scale.squeeze(1)


def pack(state):
    # {"責務":{"pack":"モデルの重みの辞書を、2 次元は int8、それ以外は fp32 の辞書にする"},"引数":{"state":"fp32 の重みの辞書"},"戻り値":{"packed":"保存用の辞書"}}
    packed = {}
    for name, w in state.items():
        if w.dim() == 2 and w.is_floating_point():
            q, scale = quantize_tensor(w.float())
            packed[name] = {"q": q, "scale": scale}
        else:
            packed[name] = {"fp": w.detach().clone()}
    return packed


def unpack(packed):
    # {"責務":{"unpack":"保存用の辞書を fp32 の重みの辞書に戻す"},"引数":{"packed":"pack の結果"},"戻り値":{"state":"fp32 の重みの辞書"}}
    state = {}
    for name, v in packed.items():
        if "q" in v:
            state[name] = v["q"].float() * v["scale"].unsqueeze(1)
        else:
            state[name] = v["fp"]
    return state


def save(out_dir, state, src_bytes):
    # {"責務":{"save":"int8 の重みと記録（大きさ・最大の誤差）を out_dir に書く"},
    #  "引数":{"out_dir":"出力先","state":"fp32 の重みの辞書","src_bytes":"元の model.pt の大きさ"},
    #  "戻り値":{"record":"記録の辞書"},"副作用":{"ファイル":"model_int8.pt と quant.json を書く"}}
    os.makedirs(out_dir, exist_ok=True)
    packed = pack(state)
    torch.save(packed, os.path.join(out_dir, WEIGHTS))
    back = unpack(packed)
    err = max((back[k] - state[k]).abs().max().item() for k in state if state[k].numel())
    record = {"format": FORMAT, "format_version": 1, "bytes": os.path.getsize(os.path.join(out_dir, WEIGHTS)),
              "source_bytes": src_bytes, "max_abs_error": round(err, 8)}
    with open(os.path.join(out_dir, RECORD), "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
    return record


def load(path):
    # {"責務":{"load":"int8 の重みのファイルを読み、fp32 の重みの辞書に戻す"},"引数":{"path":"model_int8.pt の場所"},"戻り値":{"state":"fp32 の重みの辞書"}}
    return unpack(torch.load(path, weights_only=True))
