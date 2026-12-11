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


RECOVER_MAX_STEPS = 1000  # 回復の微調整の step の上限（試験・評価を短く保つための安全な上限）
RECOVER_LR = 1e-3  # 回復の微調整の学習率（小さい枝刈りの後の重みを少しずつ直す程度）
RECOVER_VALID = 0.1  # データの末尾の割合を、損失の測定（前後の比較）に使う。微調整には使わない


# {"責務":{"recover_after_prune":"枝刈りの後に短い微調整をして、微調整の前後の検証の損失を返す（op: prune_recover）"},
#  "処理":["recover_steps（0 以上の整数・既定 0）と dataset を検査する","prune と同じ入力で派生を作る（枝刈りの結果は変えない）","派生を読み、データの末尾を検証に分けて、微調整の前の損失を測る","recover_steps が 0 より大きい時、0 の位置を保ったまま微調整する","微調整の後の損失を測る"],
#  "引数":{"req":"prune の入力（model_dir・out_dir・ratio・dataset・device・sparse）と、任意で recover_steps（既定 0）"},
#  "戻り値":{"loss_before":"微調整の前の検証の損失","loss_after":"微調整の後の検証の損失（recover_steps が 0 なら loss_before と同じ）","recover_steps":"実行した微調整の step 数"},
#  "エラー":{"ValueError":"recover_steps が負・整数でない・上限超え、dataset が無い、データが短すぎる時"},
#  "副作用":{"ファイル":"派生の成果物と記録は prune と同じ（out_dir）。微調整の重みは保存しない（測定のみ）"},
#  "補足":["微調整は枝刈りで 0 にした位置を 0 のまま保つ（削った重みが戻らないように、毎 step 後にマスクをかける）","測定は末尾 10% の検証用データで行い、微調整には残りの 90% だけを使う"]}
def recover_after_prune(req):
    import torch
    import torch.nn.functional as F
    import trainer

    # 回復の step 数を検査する（bool・小数・文字列・負の値は拒否する）
    steps = req.get("recover_steps", 0)
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError("recover_steps は 0 以上の整数で指定してください")
    if steps > RECOVER_MAX_STEPS:
        raise ValueError(f"recover_steps は {RECOVER_MAX_STEPS} 以下にしてください")
    dataset = req.get("dataset")
    if not isinstance(dataset, str) or not dataset:
        raise ValueError("recover_after_prune には dataset（損失を測るデータ）が必要です")

    # 枝刈りは既存の prune をそのまま使う（recover_steps は渡さない）
    base = {k: v for k, v in req.items() if k != "recover_steps"}
    prune(base)
    dst = base["out_dir"]

    # 派生を読み、データを学習用と検証用に分ける
    device = trainer.pick_device(req.get("device", "cpu"))
    model, cfg, merges = trainer.load_model(dst, device)
    ctx, size = cfg["context"], cfg["batch_size"]
    raw = trainer.load_tokens(dataset, trainer.dataset_kinds(req))
    tokens = trainer.encode_bpe(raw, merges, cfg.get("pre_tokenizer", "none"))
    n_valid = max(1, int(len(tokens) * RECOVER_VALID))
    train_t, valid_t = tokens[:-n_valid], tokens[-n_valid:]
    if len(train_t) <= ctx + 1 or len(valid_t) <= ctx + 1:
        raise ValueError("データが短すぎます（context より長いデータにしてください）")

    # 微調整の前の損失
    loss_before = trainer.evaluate_loss(model, valid_t, ctx, size, device)
    if steps == 0:  # 0 のときは微調整をしない（損失は同じ重みで測った値）
        return {"loss_before": float(loss_before), "loss_after": float(loss_before), "recover_steps": 0}

    # 削った位置（0 の重み）を記録し、微調整の後も 0 のまま保つ
    masks = {name: (p.detach() != 0) for name, p in model.named_parameters() if _eligible(name, p.detach())}
    opt = trainer.make_optimizer(list(model.parameters()), {"method": "adamw", "lr": RECOVER_LR})
    gen = torch.Generator().manual_seed(0)  # 同じ入力なら同じ結果になるよう、固定の種を使う
    model.train()
    for _ in range(steps):
        x, y = trainer.batch(train_t, ctx, size, gen)
        x, y = x.to(device), y.to(device)
        opt.zero_grad(set_to_none=True)
        logits = model(x)
        loss = F.cross_entropy(logits.float().reshape(-1, logits.shape[-1]), y.reshape(-1))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        with torch.no_grad():  # 削った位置を 0 に戻す（回復で削った重みが復活しないように）
            for name, p in model.named_parameters():
                if name in masks:
                    p.mul_(masks[name])

    # 微調整の後の損失
    loss_after = trainer.evaluate_loss(model, valid_t, ctx, size, device)
    return {"loss_before": float(loss_before), "loss_after": float(loss_after), "recover_steps": steps}
