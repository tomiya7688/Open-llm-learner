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
