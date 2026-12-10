# 枝刈り（U262）。線形層の小さい重みを 0 にした派生の成果物を作る。正本は変えない。
# {"責務":{"module":"線形層の重みの小さい割合を 0 にした派生を作り、0 の割合と損失の差を記録する"},
#  "処理":["割合と出力先を検査する","2 次元の浮動小数の重みだけを対象にし、語彙の表（tok・head）と正規化は除く","対象ごとに小さい |w| を 0 にする","派生フォルダに書き、0 の割合と（あれば）損失の差を記録する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"out_dir に派生の成果物と記録を書く"}}
import json
import os
import shutil

import quantize

RATIO_MAX = 0.9
EXCLUDE = ("tok.", "pos.", "head.", "norm")  # 語彙・位置の表と正規化の重みは削らない
PRUNE_FORMAT = "open-llm-learner.pruned"


def _eligible(name, tensor):
    # {"責務":{"_eligible":"枝刈りの対象（2 次元の浮動小数の線形層の重み）かを返す"},"引数":{"name":"重みの名前","tensor":"重み"},"戻り値":{"ok":"対象なら true"}}
    return tensor.dim() == 2 and tensor.is_floating_point() and not any(ex in name for ex in EXCLUDE)


def prune(req):
    # {"責務":{"prune":"小さい重みの割合 ratio を 0 にした派生を作り、0 の割合と損失の差を返す（op: prune）"},
    #  "処理":["割合（0 より大きく 0.9 以下）と出力先を検査する","対象の重みごとに |w| の小さい方から割合分を 0 にする","派生を書き、損失の差を記録する"],
    #  "引数":{"req":"model_dir・out_dir・ratio（既定 0.3）と、任意で dataset・device"},
    #  "戻り値":{"zero_fraction":"対象の重みのうち 0 の割合","pruned_tensors":"対象の重みの数","loss_delta":"損失の差（dataset があれば）"},
    #  "エラー":{"ValueError":"割合・出力先・成果物が不正な時"}}
    import torch
    import trainer

    ratio = req.get("ratio", 0.3)
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)) or not 0 < ratio <= RATIO_MAX:
        raise ValueError(f"ratio は 0 より大きく {RATIO_MAX} 以下の数にしてください")
    src, dst = quantize._need(req, "model_dir"), quantize._need(req, "out_dir")
    if os.path.realpath(src) == os.path.realpath(dst):
        raise ValueError("派生の出力先は正本と別のフォルダにしてください（正本を消さないため）")
    weights = os.path.join(src, quantize.WEIGHTS)
    if not os.path.isfile(weights):
        raise ValueError("神経の成果物（model.pt）が見つかりません")
    state = torch.load(weights, map_location="cpu", weights_only=True)
    if not isinstance(state, dict) or not state:
        raise ValueError("model.pt の中身が重みの辞書ではありません")
    pruned, total, zeros, count = {}, 0, 0, 0
    for name, t in state.items():
        if not _eligible(name, t):
            pruned[name] = t
            continue
        k = max(1, int(ratio * t.numel()))
        thr = t.abs().flatten().kthvalue(k).values
        mask = t.abs() > thr
        pruned[name] = t * mask
        total += t.numel()
        zeros += int((~mask).sum())
        count += 1
    if total == 0:
        raise ValueError("枝刈りの対象の線形層の重みがありません")
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        if name in (quantize.WEIGHTS, quantize.RECORD):
            continue
        path = os.path.join(src, name)
        if os.path.isfile(path):
            shutil.copy2(path, os.path.join(dst, name))
    sparse = req.get("sparse", False)
    if not isinstance(sparse, bool):
        raise ValueError("sparse は true か false で指定してください")
    if sparse:  # 疎な形で保存し、密な model.pt は残さない（ファイルを小さくする）
        import sparse_store
        nbytes = sparse_store.save(pruned, os.path.join(dst, sparse_store.SPARSE_FILE))
        if os.path.exists(os.path.join(dst, quantize.WEIGHTS)):
            os.remove(os.path.join(dst, quantize.WEIGHTS))
    else:
        torch.save(pruned, os.path.join(dst, quantize.WEIGHTS))
        nbytes = os.path.getsize(os.path.join(dst, quantize.WEIGHTS))
    result = {"zero_fraction": zeros / total, "pruned_tensors": count, "ratio": float(ratio),
              "sparse": sparse, "weights_bytes": nbytes}
    record = {"format": PRUNE_FORMAT, "format_version": "1", "ratio": float(ratio), "sparse": sparse,
              "zero_fraction": result["zero_fraction"], "pruned_tensors": count}
    dataset = req.get("dataset")
    if dataset:
        device = req.get("device", "cpu")
        loss_src = trainer.evaluate({"model_dir": src, "dataset": dataset, "device": device})["loss"]
        loss_dst = trainer.evaluate({"model_dir": dst, "dataset": dataset, "device": device})["loss"]
        record.update({"loss_source": loss_src, "loss_pruned": loss_dst, "loss_delta": loss_dst - loss_src})
        result.update({"loss_delta": loss_dst - loss_src})
    with open(os.path.join(dst, quantize.RECORD), "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2, sort_keys=True)
    return result
