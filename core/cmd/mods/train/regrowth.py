# Regrowth 段（U659）。枝刈り後の親から再分岐し、小さな adapter（低ランクの補正）だけを学習して容量を足す。
# {"責務":{"module":"親の成果物の重みを変えず、LoRA の adapter だけを学習して、親の参照と rank を記録した成果物を作る"},
#  "処理":["入力と親の成果物を検査する","親の重みの sha256 を測る","adapter だけを学習する","adapter.pt と regrowth.json を out_dir に書く"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"out_dir に adapter.pt と regrowth.json を書く（親のフォルダには書かない）"}}
import hashlib
import json
import os

import atomic_io

REGROWTH_FORMAT = "open-llm-learner.regrowth"
RECORD = "regrowth.json"  # 記録のファイル名
ADAPTER = "adapter.pt"  # adapter（低ランクの補正）だけの重み
RANK_MAX = 64
STEPS_MAX = 1000
LR = 1e-3
WEIGHT_FILES = ("model.pt", "sparse.pt", "model_int8.pt")  # 親の重みの候補（load_model と同じ優先順）


# {"責務":{"_sha256_file":"ファイルの sha256 を返す"},"引数":{"path":"ファイル"},"戻り値":{"sha256":"16 進"}}
def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# {"責務":{"_check_parent":"親の成果物（config.json と重み）を検査し、config と重みのパスを返す"},
#  "引数":{"parent":"親のフォルダ","arch":"期待する arch（None なら検査しない）"},"戻り値":{"cfg":"親の config","weights":"親の重みのパス"},
#  "エラー":{"ValueError":"親が読めない・arch が合わない時"}}
def _check_parent(parent, arch):
    if not isinstance(parent, str) or not parent or not os.path.isdir(parent):
        raise ValueError("親の成果物（model_dir）が見つかりません")
    cfg_path = os.path.join(parent, "config.json")
    weights = next((os.path.join(parent, n) for n in WEIGHT_FILES if os.path.isfile(os.path.join(parent, n))), None)
    if not os.path.isfile(cfg_path) or weights is None:
        raise ValueError("親の成果物に config.json と重み（model.pt など）がありません")
    try:
        with open(cfg_path, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError) as e:
        raise ValueError(f"親の config.json を読めません: {e}")
    if not isinstance(cfg, dict) or cfg.get("format") != "open-llm-learner.language-model":
        raise ValueError("親の config.json が、この MOD の言語モデルの形式ではありません")
    if arch is not None and cfg.get("arch") != arch:
        raise ValueError(f"親の arch（{cfg.get('arch')}）が指定の arch（{arch}）と合いません")
    return cfg, weights


# {"責務":{"regrow":"枝刈り後の親から再分岐し、adapter だけを学習した成果物を作る（op: regrowth）"},
#  "処理":["rank・steps・lora_target・出力先を検査する","親を検査して読む（重みの sha256 を先に測る）","adapter 以外を固定して学習する","adapter と記録を書く","親の重みの sha256 が学習前後で同じことを確かめる"],
#  "引数":{"req":"model_dir（親）・out_dir・dataset・rank（既定 4）・steps（既定 5）・lora_target（head か all。既定 head）・arch（任意。親と違えば拒否）・device"},
#  "戻り値":{"rank":"adapter の rank","steps":"学習した step 数","adapter_params":"学習した adapter の要素数","parent_sha256":"親の重みのハッシュ","loss_before":"学習前の検証の損失","loss_after":"学習後の検証の損失"},
#  "エラー":{"ValueError":"入力が不正・親が読めない・arch が合わない・出力先が親と同じ・データが短い時"},
#  "副作用":{"ファイル":"out_dir に adapter.pt と regrowth.json を書く。親は変えない"}}
def regrow(req):
    import torch
    import torch.nn.functional as F
    import trainer

    if not isinstance(req, dict):
        raise ValueError("入力は辞書で指定してください")
    rank = req.get("rank", 4)
    steps = req.get("steps", 5)
    for name, v, lo, hi in (("rank", rank, 1, RANK_MAX), ("steps", steps, 0, STEPS_MAX)):
        if isinstance(v, bool) or not isinstance(v, int) or not lo <= v <= hi:
            raise ValueError(f"{name} は {lo} 以上 {hi} 以下の整数で指定してください")
    target = req.get("lora_target", "head")
    if target not in ("head", "all"):
        raise ValueError("lora_target は head か all で指定してください")
    parent, out = req.get("model_dir"), req.get("out_dir")
    if not isinstance(out, str) or not out:
        raise ValueError("out_dir は空でない文字列で指定してください")
    dataset = req.get("dataset")
    if not isinstance(dataset, str) or not dataset:
        raise ValueError("regrowth には dataset（学習するデータ）が必要です")
    cfg, weights = _check_parent(parent, req.get("arch"))
    if os.path.realpath(parent) == os.path.realpath(out):
        raise ValueError("出力先は親と別のフォルダにしてください（親を変えないため）")
    if rank > cfg.get("d_model", rank):
        raise ValueError("rank は親の d_model 以下にしてください")
    if target == "all" and cfg.get("arch") not in ("transformer", "llama"):
        raise ValueError("lora_target が all は transformer と llama だけで使えます")
    sha_before = _sha256_file(weights)

    device = trainer.pick_device(req.get("device", "cpu"))
    try:
        model, cfg, merges = trainer.load_model(parent, device)
    except ValueError as e:  # InputError も ValueError の子。親が壊れている時の拒否
        raise ValueError(f"親を読めません: {e}")
    ctx, size = cfg["context"], cfg.get("batch_size", 4)
    raw = trainer.load_tokens(dataset, trainer.dataset_kinds(req))
    tokens = trainer.encode_bpe(raw, merges, cfg.get("pre_tokenizer", "none"))
    n_valid = max(1, int(len(tokens) * 0.1))
    train_t, valid_t = tokens[:-n_valid], tokens[-n_valid:]
    if len(train_t) <= ctx + 1 or len(valid_t) <= ctx + 1:
        raise ValueError("データが短すぎます（context より長いデータにしてください）")

    torch.manual_seed(0)  # adapter の初期値を固定する
    trainer.apply_lora(model, rank, target)  # 親の重みは requires_grad=False になり、adapter だけが学習対象になる
    trainer.set_eval_mode(model)
    loss_before = trainer.evaluate_loss(model, valid_t, ctx, size, device)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = trainer.make_optimizer(params, {"method": "adamw", "lr": LR})
    gen = torch.Generator().manual_seed(0)
    model.train()
    for _ in range(steps):
        x, y = trainer.batch(train_t, ctx, size, gen)
        x, y = x.to(device), y.to(device)
        opt.zero_grad(set_to_none=True)
        logits = model(x)
        loss = F.cross_entropy(logits.float().reshape(-1, logits.shape[-1]), y.reshape(-1))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
    trainer.set_eval_mode(model)
    loss_after = trainer.evaluate_loss(model, valid_t, ctx, size, device)

    adapter = {k: v.detach().cpu() for k, v in model.state_dict().items() if ".lora_" in k or k.startswith("lora_")}
    n_params = sum(int(v.numel()) for v in adapter.values())
    os.makedirs(out, exist_ok=True)
    atomic_io.atomic_torch_save(adapter, os.path.join(out, ADAPTER))
    prune_rec = None
    prune_path = os.path.join(parent, "quant.json")  # 枝刈りの記録があれば、親の要約に含める
    if os.path.isfile(prune_path):
        try:
            with open(prune_path, encoding="utf-8") as f:
                prune_rec = json.load(f)
        except (OSError, ValueError):
            prune_rec = None
    record = {"format": REGROWTH_FORMAT, "format_version": "1", "rank": rank, "lora_target": target,
              "steps": steps, "adapter_params": n_params, "adapter_file": ADAPTER,
              "loss_before": float(loss_before), "loss_after": float(loss_after),
              "parent": {"path": os.path.abspath(parent), "weights_file": os.path.basename(weights),
                         "sha256": sha_before,
                         "config": {k: cfg.get(k) for k in ("arch", "d_model", "n_layer", "n_head", "context")},
                         "prune_format": prune_rec.get("format") if isinstance(prune_rec, dict) else None}}
    atomic_io.atomic_write_json(os.path.join(out, RECORD), record, ensure_ascii=False, indent=2, sort_keys=True)
    if _sha256_file(weights) != sha_before:  # 親は変えない（防御の確認）
        raise ValueError("親の重みが変わってしまいました")
    return {"rank": rank, "steps": steps, "adapter_params": n_params, "parent_sha256": sha_before,
            "loss_before": float(loss_before), "loss_after": float(loss_after)}
