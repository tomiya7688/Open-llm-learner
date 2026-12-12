# 配布用の量子化版（派生 Artifact）の作成（U227）。正本の重みは消さず、別のフォルダに浮動小数点の精度を下げた重みを書く。
# {"責務":{"module":"神経の成果物の重みを fp16・bf16 に変換し、サイズと（評価文があれば）損失の差を quant.json に残す"}}
import json
import os
import shutil

import atomic_io

FORMAT = "open-llm-learner.quant"  # 派生 Artifact の形式名（quant.json の format）
FORMAT_VERSION = "1"
LEVELS = {"fp16": "float16", "bf16": "bfloat16"}  # 水準名と、重みを書き直す型
WEIGHTS = "model.pt"  # 神経の成果物の重みのファイル名
RECORD = "quant.json"  # 派生の記録（水準・サイズ・損失）のファイル名


def _need(req, key):
    # {"責務":{"_need":"必須の文字列の入力を取り出す"},"引数":{"req":"入力","key":"項目名"},"戻り値":{"value":"文字列"},"エラー":"無い・空なら ValueError"}
    value = req.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} を文字列で指定してください")
    return value


def _nbytes(state):
    # {"責務":{"_nbytes":"テンソルの辞書が占める重みの大きさ（バイト）を返す"},"引数":{"state":"名前からテンソルへの辞書"},"戻り値":{"bytes":"合計のバイト数"}}
    total = 0
    for t in state.values():
        total += t.numel() * t.element_size()
    return total


# {"責務":{"quantize":"神経の成果物から、指定の水準の派生 Artifact を作る（op: quantize）"},
#  "処理":["水準と入出力のフォルダを検査する（正本と同じ場所への書き込みは拒否）","重みを読み、浮動小数点のテンソルだけを指定の型に変換する","設定や語彙などの他のファイルは、そのまま複製する","サイズを測り、評価文があれば正本と派生の損失を測る","quant.json に記録を書く"],
#  "引数":{"req":"model_dir（正本）・out_dir（派生の出力）・level（fp16 か bf16、既定 fp16）・dataset（任意の評価文）・device（任意）"},
#  "戻り値":{"level":"水準","bytes_before":"変換前の重みの大きさ","bytes_after":"変換後の重みの大きさ","loss_source":"正本の損失（評価文がある時）","loss_quant":"派生の損失（評価文がある時）"},
#  "副作用":{"ファイル":"out_dir に重み・複製したファイル・quant.json を書く"},
#  "エラー":"水準・フォルダ・重みの誤りは ValueError"}
def quantize(req):
    import torch
    import trainer

    level = req.get("level", "fp16")
    # 文字列でない水準（リストなど）は、集合の照合で型の誤りにせず、入力の誤りとして拒否する
    if not isinstance(level, str) or level not in LEVELS:
        raise ValueError(f"水準は {', '.join(LEVELS)} のどれかにしてください")
    src = _need(req, "model_dir")
    dst = _need(req, "out_dir")
    if os.path.realpath(src) == os.path.realpath(dst):
        raise ValueError("派生の出力先は正本と別のフォルダにしてください（正本を消さないため）")
    weights = os.path.join(src, WEIGHTS)
    sparse_path = os.path.join(src, "sparse.pt")  # 疎な保存の枝刈り（U290）。密な model.pt が無い時は、読み戻して量子化する
    if os.path.isfile(weights):
        state = torch.load(weights, map_location="cpu", weights_only=True)
    elif os.path.isfile(sparse_path):
        import sparse_store
        state = sparse_store.load(sparse_path)
    else:
        raise ValueError("神経の成果物（model.pt）が見つかりません")
    if not isinstance(state, dict) or not state:
        raise ValueError("model.pt の中身が重みの辞書ではありません")
    target = getattr(torch, LEVELS[level])
    converted = {k: (t.to(target) if t.is_floating_point() else t) for k, t in state.items()}

    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        if name in (WEIGHTS, RECORD, "sparse.pt"):  # 量子化の出力は密な model.pt（疎な保存の元ファイルは残さない）
            continue
        path = os.path.join(src, name)
        if os.path.isfile(path):
            shutil.copy2(path, os.path.join(dst, name))
    atomic_io.atomic_torch_save(converted, os.path.join(dst, WEIGHTS))

    before, after = _nbytes(state), _nbytes(converted)
    record = {"format": FORMAT, "format_version": FORMAT_VERSION, "level": level,
              "source": "fp32", "bytes_before": before, "bytes_after": after}
    result = {"level": level, "bytes_before": before, "bytes_after": after}
    dataset = req.get("dataset")
    if dataset:
        device = req.get("device", "cpu")
        loss_src = trainer.evaluate({"model_dir": src, "dataset": dataset, "device": device})["loss"]
        loss_dst = trainer.evaluate({"model_dir": dst, "dataset": dataset, "device": device})["loss"]
        record.update({"loss_source": loss_src, "loss_quant": loss_dst, "loss_delta": loss_dst - loss_src})
        result.update({"loss_source": loss_src, "loss_quant": loss_dst})
    atomic_io.atomic_write_json(os.path.join(dst, RECORD), record, ensure_ascii=False, indent=2, sort_keys=True)
    return result


Q4_0_TYPE_ID = 2  # ggml の Q4_0 の型番号（F32=0・F16=1・Q8_0=8 と同じ表）
Q4_0_BLOCK = 32  # 1 ブロックの要素数
Q4_0_BYTES = 18  # 1 ブロックのバイト数（f16 の scale 2 + 4 ビット 32 個 = 16）


# {"責務":{"quantize_q4_0":"テンソルを ggml の Q4_0 のバイト列にする（32 要素ごとに f16 の scale 1 つ + 4 ビット 32 個、1 ブロック 18 バイト）"},
#  "処理":["要素数が 32 の倍数か確かめる","32 要素ごとに、絶対値が最大の要素（符号つき）を -8 で割って scale にする（f16 に丸める）","q = clamp(floor(x/scale + 8.5), 0, 15) とする","要素 j の下位 4 ビットに前半（j 番目）、上位 4 ビットに後半（j+16 番目）を詰める"],
#  "引数":{"tensor":"量子化するテンソル（形は問わない。平坦化して使う）","name":"エラー表示用のテンソル名"},
#  "戻り値":{"raw":"ブロックの並び（バイト列。長さ = 要素数/32 × 18）"},
#  "エラー":"要素数が 32 の倍数でない時は ValueError",
#  "補足":["trainer.write_gguf の dtype に q4_0（型番号 2）を足す時は、この関数を q8_0 と同じ位置で呼ぶ","scale は書く f16 に丸めてから割る（読み戻した値との誤差を scale の約 1 倍以内にするため）"]}
def quantize_q4_0(tensor, name="tensor"):
    import numpy as np
    import torch

    flat = tensor.detach().to(torch.float32).contiguous().reshape(-1)
    if flat.numel() % Q4_0_BLOCK:
        raise ValueError(f"q4_0 は要素数が 32 の倍数のテンソルだけ書けます（{name}: {flat.numel()} 要素）")
    blocks = flat.reshape(-1, Q4_0_BLOCK)
    # 絶対値が最大の要素（符号つき）を -8 に当てる。ggml の quantize_row_q4_0_ref と同じ
    idx = blocks.abs().argmax(dim=1, keepdim=True)
    biggest = blocks.gather(1, idx)
    scale = (biggest / -8.0).to(torch.float16)
    sf = scale.to(torch.float32)
    safe = torch.where(sf == 0, torch.ones_like(sf), sf)
    q = torch.where(sf == 0, torch.full_like(blocks, 8.0), torch.floor(blocks / safe + 8.5)).clamp(0, 15).to(torch.uint8)
    packed = (q[:, :16] | (q[:, 16:] << 4)).numpy()
    head = scale.numpy().reshape(-1, 1).view(np.uint8)  # （ブロック数, 2）のバイト
    return np.concatenate([head, packed], axis=1).tobytes()


# {"責務":{"dequantize_q4_0":"Q4_0 のバイト列を f32 のテンソルに戻す（往復の誤差を確かめるために使う）"},
#  "引数":{"raw":"quantize_q4_0 のバイト列","shape":"戻す形（要素数の積がブロックの要素数と合うこと）"},"戻り値":{"tensor":"f32 のテンソル"},
#  "エラー":"長さが 18 の倍数でない・形と合わない時は ValueError"}
def dequantize_q4_0(raw, shape):
    import numpy as np
    import torch

    if len(raw) % Q4_0_BYTES:
        raise ValueError("Q4_0 のバイト列の長さが 18 の倍数ではありません")
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, Q4_0_BYTES)
    scale = torch.from_numpy(arr[:, :2].copy().view(np.float16).astype(np.float32))  # （ブロック数, 1）
    qs = torch.from_numpy(arr[:, 2:].astype(np.int64))
    q = torch.cat([qs & 15, qs >> 4], dim=1).to(torch.float32)
    out = ((q - 8.0) * scale).reshape(-1)
    n = 1
    for s in shape:
        n *= s
    if out.numel() != n:
        raise ValueError("形と Q4_0 のバイト列の要素数が合いません")
    return out.reshape(shape)


Q5_0_TYPE_ID = 6  # ggml の Q5_0 の型番号
Q4_1_TYPE_ID = 3  # ggml の Q4_1 の型番号
Q5_1_TYPE_ID = 7  # ggml の Q5_1 の型番号
QUANT_BLOCK = 32  # q5_0・q4_1・q5_1 の 1 ブロックの要素数
Q5_0_BYTES = 22  # f16 の scale 2 + 上位ビット 4 + 4 ビット 16 = 22
Q4_1_BYTES = 20  # f16 の scale 2 + f16 の min 2 + 4 ビット 16 = 20
Q5_1_BYTES = 24  # f16 の scale 2 + f16 の min 2 + 上位ビット 4 + 4 ビット 16 = 24


# {"責務":{"_blocks_of":"テンソルを 32 要素ごとのブロックの行列（f32）にする"},
#  "引数":{"tensor":"テンソル","name":"エラー表示用の名前","kind":"型名（エラー文用）"},"戻り値":{"blocks":"（ブロック数, 32）の f32 テンソル"},
#  "エラー":"テンソルでない・空・要素数が 32 の倍数でない・有限でない値を含む時は ValueError"}
def _blocks_of(tensor, name, kind):
    import torch

    if not isinstance(tensor, torch.Tensor):
        raise ValueError(f"{kind}: {name} がテンソルではありません")
    flat = tensor.detach().to(torch.float32).contiguous().reshape(-1)
    if flat.numel() == 0:
        raise ValueError(f"{kind}: {name} が空です")
    if flat.numel() % QUANT_BLOCK:
        raise ValueError(f"{kind} は要素数が 32 の倍数のテンソルだけ書けます（{name}: {flat.numel()} 要素）")
    if not bool(torch.isfinite(flat).all()):
        raise ValueError(f"{kind}: {name} に NaN か無限大があります")
    return flat.reshape(-1, QUANT_BLOCK)


# {"責務":{"_split_q5":"5 ビットの値（0〜31）を、上位ビットの 32 ビット整数（リトルエンディアン 4 バイト）と、下位 4 ビットを前半・後半で詰めた 16 バイトに分ける"},
#  "引数":{"q":"（ブロック数, 32）の uint8（0〜31）"},"戻り値":{"qh":"（ブロック数, 4）の uint8","low":"（ブロック数, 16）の uint8"}}
def _split_q5(q):
    import numpy as np

    bits = ((q >> 4) & 1).numpy().astype(np.uint32)  # 要素 j の最上位ビット
    qh = (bits << np.arange(QUANT_BLOCK, dtype=np.uint32)).sum(axis=1).astype("<u4")
    low = (q[:, :16] & 15) | ((q[:, 16:] & 15) << 4)
    return qh.reshape(-1, 1).view(np.uint8), low.numpy()


# {"責務":{"quantize_q5_0":"テンソルを ggml の Q5_0 のバイト列にする（32 要素ごとに f16 の scale + 上位ビット 4 バイト + 4 ビット 16 バイト、22 バイト）"},
#  "処理":["要素数が 32 の倍数か・有限か確かめる","絶対値が最大の要素（符号つき）を -16 で割って scale にする（f16 に丸める）","q = clamp(floor(x/scale + 16.5), 0, 31) とする","下位 4 ビットは Q4_0 と同じ並び、5 ビット目は 32 ビットの qh の j 番目に詰める"],
#  "引数":{"tensor":"量子化するテンソル","name":"エラー表示用の名前"},"戻り値":{"raw":"ブロックの並び（長さ = 要素数/32 × 22）"},
#  "エラー":"要素数が 32 の倍数でない・空・非有限は ValueError"}
def quantize_q5_0(tensor, name="tensor"):
    import numpy as np
    import torch

    blocks = _blocks_of(tensor, name, "q5_0")
    idx = blocks.abs().argmax(dim=1, keepdim=True)
    scale = (blocks.gather(1, idx) / -16.0).to(torch.float16)
    sf = scale.to(torch.float32)
    safe = torch.where(sf == 0, torch.ones_like(sf), sf)
    q = torch.where(sf == 0, torch.full_like(blocks, 16.0), torch.floor(blocks / safe + 16.5)).clamp(0, 31).to(torch.uint8)
    qh, low = _split_q5(q)
    head = scale.numpy().reshape(-1, 1).view(np.uint8)
    return np.concatenate([head, qh, low], axis=1).tobytes()


# {"責務":{"quantize_q4_1":"テンソルを ggml の Q4_1 のバイト列にする（32 要素ごとに f16 の scale と min + 4 ビット 16 バイト、20 バイト）"},
#  "処理":["32 要素ごとの最小 m と最大から scale = (max-min)/15 を作り、どちらも f16 に丸める","q = clamp(floor((x-m)/scale + 0.5), 0, 15) とする","並びは Q4_0 と同じ（下位に前半、上位に後半）"],
#  "引数":{"tensor":"量子化するテンソル","name":"エラー表示用の名前"},"戻り値":{"raw":"ブロックの並び（長さ = 要素数/32 × 20）"},
#  "エラー":"要素数が 32 の倍数でない・空・非有限は ValueError"}
def quantize_q4_1(tensor, name="tensor"):
    import numpy as np
    import torch

    blocks = _blocks_of(tensor, name, "q4_1")
    mn = blocks.min(dim=1, keepdim=True).values
    mx = blocks.max(dim=1, keepdim=True).values
    scale = ((mx - mn) / 15.0).to(torch.float16)
    m16 = mn.to(torch.float16)
    sf, mf = scale.to(torch.float32), m16.to(torch.float32)
    safe = torch.where(sf == 0, torch.ones_like(sf), sf)
    q = torch.where(sf == 0, torch.zeros_like(blocks), torch.floor((blocks - mf) / safe + 0.5)).clamp(0, 15).to(torch.uint8)
    packed = (q[:, :16] | (q[:, 16:] << 4)).numpy()
    head = np.concatenate([scale.numpy().reshape(-1, 1).view(np.uint8), m16.numpy().reshape(-1, 1).view(np.uint8)], axis=1)
    return np.concatenate([head, packed], axis=1).tobytes()


# {"責務":{"quantize_q5_1":"テンソルを ggml の Q5_1 のバイト列にする（32 要素ごとに f16 の scale と min + 上位ビット 4 バイト + 4 ビット 16 バイト、24 バイト）"},
#  "処理":["scale = (max-min)/31（f16 に丸める）、m = min（f16）","q = clamp(floor((x-m)/scale + 0.5), 0, 31) とする","5 ビット目は Q5_0 と同じく qh に詰める"],
#  "引数":{"tensor":"量子化するテンソル","name":"エラー表示用の名前"},"戻り値":{"raw":"ブロックの並び（長さ = 要素数/32 × 24）"},
#  "エラー":"要素数が 32 の倍数でない・空・非有限は ValueError"}
def quantize_q5_1(tensor, name="tensor"):
    import numpy as np
    import torch

    blocks = _blocks_of(tensor, name, "q5_1")
    mn = blocks.min(dim=1, keepdim=True).values
    mx = blocks.max(dim=1, keepdim=True).values
    scale = ((mx - mn) / 31.0).to(torch.float16)
    m16 = mn.to(torch.float16)
    sf, mf = scale.to(torch.float32), m16.to(torch.float32)
    safe = torch.where(sf == 0, torch.ones_like(sf), sf)
    q = torch.where(sf == 0, torch.zeros_like(blocks), torch.floor((blocks - mf) / safe + 0.5)).clamp(0, 31).to(torch.uint8)
    qh, low = _split_q5(q)
    head = np.concatenate([scale.numpy().reshape(-1, 1).view(np.uint8), m16.numpy().reshape(-1, 1).view(np.uint8)], axis=1)
    return np.concatenate([head, qh, low], axis=1).tobytes()


# {"責務":{"_check_raw":"逆量子化の入力（バイト列と形）を検査し、ブロックの行列を返す"},
#  "引数":{"raw":"バイト列","shape":"形","size":"1 ブロックのバイト数","kind":"型名"},"戻り値":{"arr":"（ブロック数, size）の uint8"},
#  "エラー":"bytes でない・空・長さが size の倍数でない・形と要素数が合わない時は ValueError"}
def _check_raw(raw, shape, size, kind):
    import numpy as np

    if not isinstance(raw, (bytes, bytearray)):
        raise ValueError(f"{kind} のバイト列が bytes ではありません")
    if len(raw) == 0 or len(raw) % size:
        raise ValueError(f"{kind} のバイト列の長さが {size} の倍数ではありません")
    n = 1
    for s in shape:
        n *= s
    arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, size)
    if arr.shape[0] * QUANT_BLOCK != n:
        raise ValueError(f"形と {kind} のバイト列の要素数が合いません")
    return arr


# {"責務":{"_unpack_q5":"qh（4 バイト）と下位 4 ビットから 5 ビットの値（f32）を復元する"},
#  "引数":{"qh":"（ブロック数, 4）の uint8","qs":"（ブロック数, 16）の uint8"},"戻り値":{"q":"（ブロック数, 32）の f32"}}
def _unpack_q5(qh, qs):
    import numpy as np
    import torch

    bits = qh.copy().view("<u4").astype(np.uint32).reshape(-1, 1)
    high = ((bits >> np.arange(QUANT_BLOCK, dtype=np.uint32)) & 1).astype(np.int64) << 4
    qs = qs.astype(np.int64)
    low = np.concatenate([qs & 15, qs >> 4], axis=1)
    return torch.from_numpy(low | high).to(torch.float32)


# {"責務":{"dequantize_q5_0":"Q5_0 のバイト列を f32 のテンソルに戻す"},"引数":{"raw":"quantize_q5_0 のバイト列","shape":"戻す形"},"戻り値":{"tensor":"f32 のテンソル"},"エラー":"長さ・形の不一致は ValueError"}
def dequantize_q5_0(raw, shape):
    import numpy as np
    import torch

    arr = _check_raw(raw, shape, Q5_0_BYTES, "Q5_0")
    scale = torch.from_numpy(arr[:, :2].copy().view(np.float16).astype(np.float32))
    q = _unpack_q5(arr[:, 2:6], arr[:, 6:])
    return ((q - 16.0) * scale).reshape(tuple(shape))


# {"責務":{"dequantize_q4_1":"Q4_1 のバイト列を f32 のテンソルに戻す"},"引数":{"raw":"quantize_q4_1 のバイト列","shape":"戻す形"},"戻り値":{"tensor":"f32 のテンソル"},"エラー":"長さ・形の不一致は ValueError"}
def dequantize_q4_1(raw, shape):
    import numpy as np
    import torch

    arr = _check_raw(raw, shape, Q4_1_BYTES, "Q4_1")
    scale = torch.from_numpy(arr[:, :2].copy().view(np.float16).astype(np.float32))
    m = torch.from_numpy(arr[:, 2:4].copy().view(np.float16).astype(np.float32))
    qs = arr[:, 4:].astype(np.int64)
    q = torch.from_numpy(np.concatenate([qs & 15, qs >> 4], axis=1)).to(torch.float32)
    return (q * scale + m).reshape(tuple(shape))


# {"責務":{"dequantize_q5_1":"Q5_1 のバイト列を f32 のテンソルに戻す"},"引数":{"raw":"quantize_q5_1 のバイト列","shape":"戻す形"},"戻り値":{"tensor":"f32 のテンソル"},"エラー":"長さ・形の不一致は ValueError"}
def dequantize_q5_1(raw, shape):
    import numpy as np
    import torch

    arr = _check_raw(raw, shape, Q5_1_BYTES, "Q5_1")
    scale = torch.from_numpy(arr[:, :2].copy().view(np.float16).astype(np.float32))
    m = torch.from_numpy(arr[:, 2:4].copy().view(np.float16).astype(np.float32))
    q = _unpack_q5(arr[:, 4:8], arr[:, 8:])
    return (q * scale + m).reshape(tuple(shape))


# GGUF の量子化の型名から、(ggml の型番号, 量子化関数) への対応（U563）。trainer.write_gguf はこの表で 2 次元以上のテンソルを量子化できる
GGUF_BLOCK_QUANTS = {
    "q4_0": (Q4_0_TYPE_ID, quantize_q4_0), "q5_0": (Q5_0_TYPE_ID, quantize_q5_0),
    "q4_1": (Q4_1_TYPE_ID, quantize_q4_1), "q5_1": (Q5_1_TYPE_ID, quantize_q5_1),
}
