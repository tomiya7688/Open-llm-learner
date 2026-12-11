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
