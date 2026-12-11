# 枝刈り（U262）。線形層の小さい重みを 0 にした派生の成果物を作る。正本は変えない。
# {"責務":{"module":"線形層の重みの小さい割合を 0 にした派生を作り、0 の割合と損失の差を記録する"},
#  "処理":["割合と出力先を検査する","2 次元の浮動小数の重みだけを対象にし、語彙の表（tok・head）と正規化は除く","対象ごとに小さい |w| を 0 にする","派生フォルダに書き、0 の割合と（あれば）損失の差を記録する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"out_dir に派生の成果物と記録を書く"}}
import json
import os
import shutil

import atomic_io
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
        atomic_io.atomic_torch_save(pruned, os.path.join(dst, quantize.WEIGHTS))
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
    atomic_io.atomic_write_json(os.path.join(dst, quantize.RECORD), record, ensure_ascii=False, indent=2,
                                sort_keys=True)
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
#  "補足":["save_recovered が true の時だけ、回復後の重みを out_dir の model.pt に書き戻す（U527）","微調整は枝刈りで 0 にした位置を 0 のまま保つ（削った重みが戻らないように、毎 step 後にマスクをかける）","測定は末尾 10% の検証用データで行い、微調整には残りの 90% だけを使う"]}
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
    if req.get("save_recovered") is True and os.path.isfile(os.path.join(dst, quantize.WEIGHTS)):
        # 複数ラウンド用: 回復後の重みを派生に書き戻す（密な保存のときだけ。0 の位置は保たれている）
        atomic_io.atomic_torch_save({k: v.detach().cpu() for k, v in model.state_dict().items()},
                                    os.path.join(dst, quantize.WEIGHTS))
    return {"loss_before": float(loss_before), "loss_after": float(loss_after), "recover_steps": steps}


STRUCT_METHOD = "structured"  # 記録の方法の名前（チャネルを削る構造化の枝刈り）


# {"責務":{"_ffn_groups":"層ごとの FFN の組（行を削る重みの名前・バイアス・列を削る次の層の重みの名前）を挙げる"},
#  "処理":["linear1 の名前から層の接頭辞を取り、linear2 が揃う層を組にする","gate・up・down（SwiGLU 型）の層も同じように組にする","バイアスは linear1 にだけ有る時に含める"],
#  "引数":{"state":"名前からテンソルへの辞書"},
#  "戻り値":{"groups":"層ごとの組（rows: 行を削る重みの名前の列、bias: バイアスの名前か None、down: 列を削る重みの名前）の列"},
#  "補足":["GELU 型（linear1・linear2）と SwiGLU 型（gate・up・down）の両方を扱う","片方しか無い層は対象にしない"]}
def _ffn_groups(state):
    groups = []
    # GELU 型: linear1 の行（出力チャネル）と、linear2 の列（入力）を組にする
    for p in sorted({n[: -len("linear1.weight")] for n in state if n.endswith("linear1.weight")}):
        if p + "linear2.weight" in state:
            bias = p + "linear1.bias" if p + "linear1.bias" in state else None
            groups.append({"rows": [p + "linear1.weight"], "bias": bias, "down": p + "linear2.weight"})
    # SwiGLU 型: gate と up の行を、down の列と組にする（gate と up は同じチャネルを持つ）
    for p in sorted({n[: -len("gate.weight")] for n in state if n.endswith("gate.weight")}):
        if p + "up.weight" in state and p + "down.weight" in state:
            groups.append({"rows": [p + "gate.weight", p + "up.weight"], "bias": None, "down": p + "down.weight"})
    return groups


IMPORTANCE_KINDS = ("norm", "activation")  # 重要度の指標（重みのノルム・活性化の大きさ）
ACT_BATCHES = 4  # 活性化の測定に使うバッチ数（短く保つための上限）


# {"責務":{"_head_groups":"層ごとの注意の頭の組（qkv の重み・バイアス・出力の proj の重みの名前）を挙げる"},
#  "処理":["qkv.weight の名前から層の接頭辞を取り、proj.weight が揃う層を組にする"],
#  "引数":{"state":"名前からテンソルへの辞書"},
#  "戻り値":{"groups":"組（prefix・qkv・bias・proj）の列"},
#  "補足":["qkv は問い・鍵・値を縦に並べた（3d, d）の重み。片方しか無い層は対象にしない"]}
def _head_groups(state):
    groups = []
    for p in sorted({n[: -len("qkv.weight")] for n in state if n.endswith("qkv.weight")}):
        if p + "proj.weight" in state:
            bias = p + "qkv.bias" if p + "qkv.bias" in state else None
            groups.append({"prefix": p, "qkv": p + "qkv.weight", "bias": bias, "proj": p + "proj.weight"})
    return groups


# {"責務":{"_activation_stats":"データを数バッチ流し、FFN のチャネルと注意の頭の活性化の平均の大きさを測る"},
#  "処理":["モデルを読み、データを符号化する","linear1 の出力（ゲル後）と proj の入力（頭ごと）に hook を付ける","固定の種で数バッチを流して絶対値の平均を集める"],
#  "引数":{"src":"成果物のフォルダ","dataset":"データ","req":"device・dataset_kinds を含む入力"},
#  "戻り値":{"ffn":"接頭辞からチャネルごとの平均の辞書","head":"接頭辞から頭ごとの平均の辞書"},
#  "エラー":{"ValueError":"データが短すぎる時"},
#  "補足":["重みは変えない（測定のみ）"]}
def _activation_stats(src, dataset, req):
    import torch
    import torch.nn.functional as F
    import trainer

    device = trainer.pick_device(req.get("device", "cpu"))
    model, cfg, merges = trainer.load_model(src, device)
    raw = trainer.load_tokens(dataset, trainer.dataset_kinds(req))
    tokens = trainer.encode_bpe(raw, merges, cfg.get("pre_tokenizer", "none"))
    ctx, size = cfg["context"], cfg["batch_size"]
    if len(tokens) <= ctx + 1:
        raise ValueError("データが短すぎます（context より長いデータにしてください）")
    ffn, head, sums = {}, {}, {}
    hooks = []

    def add(store, key, vec):
        # 平均の和と回数を貯める
        acc = sums.setdefault((id(store), key), [store, key, torch.zeros_like(vec), 0])
        acc[2] += vec
        acc[3] += 1

    for name, mod in model.named_modules():
        if name.endswith("linear1") and hasattr(mod, "weight"):
            pre = name[: -len("linear1")]
            hooks.append(mod.register_forward_hook(
                lambda m, i, o, pre=pre: add(ffn, pre, F.gelu(o).abs().float().mean(dim=(0, 1)).detach())))
        if name.endswith("proj") and name[: -len("proj")] + "qkv" in dict(model.named_modules()):
            pre, h = name[: -len("proj")], model.blocks[0].heads
            hooks.append(mod.register_forward_pre_hook(
                lambda m, i, pre=pre, h=h: add(head, pre, i[0].abs().float().reshape(*i[0].shape[:2], h, -1)
                                               .mean(dim=(0, 1, 3)).detach())))
    gen = torch.Generator().manual_seed(0)
    model.eval()
    with torch.no_grad():
        for _ in range(ACT_BATCHES):
            x, _y = trainer.batch(tokens, ctx, size, gen)
            model(x.to(device))
    for h in hooks:
        h.remove()
    for store, key, total, n in sums.values():
        store[key] = (total / n).cpu()
    return {"ffn": ffn, "head": head}


# {"責務":{"_read_n_head":"成果物の config.json から注意の頭の数を読む"},"引数":{"src":"成果物のフォルダ"},"戻り値":{"n_head":"頭の数（読めなければ 0）"}}
def _read_n_head(src):
    try:
        with open(os.path.join(src, "config.json"), encoding="utf-8") as f:
            n = json.load(f).get("n_head", 0)
    except (OSError, ValueError):
        return 0
    return n if isinstance(n, int) and not isinstance(n, bool) else 0


# {"責務":{"structured_prune":"中間層（FFN）の出力チャネルを、行の L2 ノルムの小さい順に ratio の割合まで削り、次の層の対応する列も 0 にした派生を作る（op: structured_prune）"},
#  "処理":["割合（0 以上 0.9 以下の有限の数）と出力先を検査する","model.pt を読み、FFN の組を挙げる","組ごとに、チャネルの大きさ（複数の行なら二乗和の平方根）を測り、小さい順に int(ratio × チャネル数) 本を選ぶ","選んだ行（重み・バイアス）と次の層の対応する列を 0 にする","派生を書き、0 の割合と（あれば）損失の差を記録する"],
#  "引数":{"req":"model_dir・out_dir・ratio（既定 0.3）と、任意で dataset・device・sparse・head_ratio（注意の頭を削る割合、既定 0）・importance（norm か activation、既定 norm。activation は dataset が必要）"},
#  "戻り値":{"zero_fraction":"削った層の重み（バイアスを含む）のうち 0 の割合","pruned_channels":"削ったチャネルの数","total_channels":"FFN のチャネルの総数","pruned_heads":"削った頭の数","total_heads":"頭の総数","loss_delta":"損失の差（dataset があれば）"},
#  "エラー":{"ValueError":"割合・出力先・成果物が不正な時、対象の FFN が無い時"},
#  "副作用":{"ファイル":"out_dir に派生の成果物（model.pt か疎な形）と quant.json を書く。正本は変えない"},
#  "補足":["ratio 0 は何も削らず、重みは元と同じになる","削る列の 0 は、チャネルの出力を 0 にする（バイアスも 0 にする）","head_ratio が 0 より大きい時、qkv の頭の行（問い・鍵・値）と proj の対応する列を 0 にして頭の出力を 0 にする（U526）","importance が activation の時、FFN のチャネルと頭は活性化の平均の大きさの小さい順に削る（SwiGLU の組は norm のまま）","head_ratio=0 と importance=norm の既定では従来と同じ結果になる"]}
def structured_prune(req):
    import math
    import torch
    import trainer

    # 割合の検査（bool・文字列・NaN・無限大・範囲外は拒否する）
    ratio = req.get("ratio", 0.3)
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)) or not math.isfinite(ratio) \
            or not 0 <= ratio <= RATIO_MAX:
        raise ValueError(f"ratio は 0 以上 {RATIO_MAX} 以下の数にしてください")
    src, dst = quantize._need(req, "model_dir"), quantize._need(req, "out_dir")
    if os.path.realpath(src) == os.path.realpath(dst):
        raise ValueError("派生の出力先は正本と別のフォルダにしてください（正本を消さないため）")
    weights = os.path.join(src, quantize.WEIGHTS)
    if not os.path.isfile(weights):
        raise ValueError("神経の成果物（model.pt）が見つかりません")
    state = torch.load(weights, map_location="cpu", weights_only=True)
    if not isinstance(state, dict) or not state:
        raise ValueError("model.pt の中身が重みの辞書ではありません")
    # 頭の割合と重要度の指標の検査（既定は従来どおり: 頭は削らず、重みのノルムで決める）
    head_ratio = req.get("head_ratio", 0)
    if isinstance(head_ratio, bool) or not isinstance(head_ratio, (int, float)) or not math.isfinite(head_ratio) \
            or not 0 <= head_ratio <= RATIO_MAX:
        raise ValueError(f"head_ratio は 0 以上 {RATIO_MAX} 以下の数にしてください")
    importance = req.get("importance", "norm")
    if importance not in IMPORTANCE_KINDS:
        raise ValueError(f"importance は {list(IMPORTANCE_KINDS)} のどれかにしてください")
    if importance == "activation" and not req.get("dataset"):
        raise ValueError("importance が activation の時は dataset（活性化を測るデータ）が必要です")
    groups = _ffn_groups(state)
    hgroups = _head_groups(state) if head_ratio > 0 else []
    if not groups and not hgroups:
        raise ValueError("構造化の枝刈りの対象（中間層の線形層）がありません")
    if head_ratio > 0 and not hgroups:
        raise ValueError("注意の頭の枝刈りの対象（qkv・proj）がありません")
    stats = _activation_stats(src, req["dataset"], req) if importance == "activation" else {"ffn": {}, "head": {}}

    # 組ごとに、チャネルの大きさの小さい順に削る（元の重みは変えず、複製を書き換える）
    pruned = dict(state)
    total_ch = dropped_ch = count = zeros = numel = 0
    for g in groups:
        # 各チャネル（行）の大きさ。複数の行（gate・up）があれば二乗和の平方根
        score = sum(state[n].float().pow(2).sum(dim=1) for n in g["rows"]).sqrt()
        act = stats["ffn"].get(g["rows"][0][: -len("linear1.weight")])
        if act is not None and len(g["rows"]) == 1 and act.numel() == score.numel():
            score = act  # 活性化の指標（GELU 型の組だけ）
        n_ch = score.numel()
        k = int(ratio * n_ch)
        drop = torch.argsort(score)[:k]  # 小さい順の先頭 k 本
        total_ch += n_ch
        dropped_ch += k
        touched = []
        for name in g["rows"]:  # 削るチャネルの行を 0 にする
            w = state[name].clone()
            w[drop] = 0
            pruned[name] = w
            touched.append(w)
        if g["bias"] is not None:  # バイアスも 0 にして、チャネルの出力を完全に 0 にする
            b = state[g["bias"]].clone()
            b[drop] = 0
            pruned[g["bias"]] = b
            touched.append(b)
        d = state[g["down"]].clone()  # 次の層の対応する入力（列）を 0 にする
        d[:, drop] = 0
        pruned[g["down"]] = d
        touched.append(d)
        for t in touched:
            count += 1
            numel += t.numel()
            zeros += int((t == 0).sum())

    # 注意の頭を、重要度の小さい順に削る（qkv の頭の行と proj の対応する列を 0 にする）
    total_heads = dropped_heads = 0
    if hgroups:
        n_head = _read_n_head(src)
    for g in hgroups:
        w = state[g["qkv"]]
        d = w.shape[1]
        if n_head <= 0 or d % n_head != 0 or w.shape[0] != 3 * d:
            raise ValueError("config.json の n_head と qkv の形が合いません")
        hd = d // n_head
        # 頭 h の行は、問い・鍵・値の三つの塊の h*hd から (h+1)*hd まで
        idx = lambda h: [r for part in range(3) for r in range(part * d + h * hd, part * d + (h + 1) * hd)]
        proj = state[g["proj"]]
        act = stats["head"].get(g["prefix"])
        if act is not None and act.numel() == n_head:
            score = act
        else:
            score = torch.stack([(w[idx(h)].float().pow(2).sum() + proj[:, h * hd:(h + 1) * hd].float().pow(2).sum()).sqrt()
                                 for h in range(n_head)])
        k = int(head_ratio * n_head)
        total_heads += n_head
        dropped_heads += k
        qw, pw = w.clone(), proj.clone()
        qb = state[g["bias"]].clone() if g["bias"] else None
        for h in torch.argsort(score)[:k].tolist():
            qw[idx(h)] = 0
            if qb is not None:
                qb[idx(h)] = 0
            pw[:, h * hd:(h + 1) * hd] = 0
        pruned[g["qkv"]], pruned[g["proj"]] = qw, pw
        touched = [qw, pw] + ([qb] if qb is not None else [])
        if qb is not None:
            pruned[g["bias"]] = qb
        for t in touched:
            count += 1
            numel += t.numel()
            zeros += int((t == 0).sum())

    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):  # 重み以外の付属のファイルは複製する（既存の prune と同じ）
        if name in (quantize.WEIGHTS, quantize.RECORD):
            continue
        path = os.path.join(src, name)
        if os.path.isfile(path):
            shutil.copy2(path, os.path.join(dst, name))
    sparse = req.get("sparse", False)
    if not isinstance(sparse, bool):
        raise ValueError("sparse は true か false で指定してください")
    if sparse:  # 疎な形で保存し、密な model.pt は残さない
        import sparse_store
        nbytes = sparse_store.save(pruned, os.path.join(dst, sparse_store.SPARSE_FILE))
        if os.path.exists(os.path.join(dst, quantize.WEIGHTS)):
            os.remove(os.path.join(dst, quantize.WEIGHTS))
    else:
        atomic_io.atomic_torch_save(pruned, os.path.join(dst, quantize.WEIGHTS))
        nbytes = os.path.getsize(os.path.join(dst, quantize.WEIGHTS))

    zero_fraction = zeros / numel if numel else 0.0
    result = {"zero_fraction": zero_fraction, "pruned_channels": dropped_ch, "total_channels": total_ch,
              "pruned_tensors": count, "ratio": float(ratio), "sparse": sparse, "weights_bytes": nbytes,
              "pruned_heads": dropped_heads, "total_heads": total_heads}
    record = {"format": PRUNE_FORMAT, "format_version": "1", "method": STRUCT_METHOD, "ratio": float(ratio),
              "sparse": sparse, "zero_fraction": zero_fraction, "pruned_channels": dropped_ch,
              "total_channels": total_ch, "pruned_tensors": count}
    if head_ratio > 0 or importance != "norm":  # 拡張を使った時だけ記録に足す（既定の記録は従来のまま）
        record.update({"head_ratio": float(head_ratio), "importance": importance,
                       "pruned_heads": dropped_heads, "total_heads": total_heads})
    dataset = req.get("dataset")
    if dataset:  # 損失の差を、正本と派生で同じデータに対して測る
        device = req.get("device", "cpu")
        loss_src = trainer.evaluate({"model_dir": src, "dataset": dataset, "device": device})["loss"]
        loss_dst = trainer.evaluate({"model_dir": dst, "dataset": dataset, "device": device})["loss"]
        record.update({"loss_source": loss_src, "loss_pruned": loss_dst, "loss_delta": loss_dst - loss_src})
        result.update({"loss_delta": loss_dst - loss_src})
    atomic_io.atomic_write_json(os.path.join(dst, quantize.RECORD), record, ensure_ascii=False, indent=2,
                                sort_keys=True)
    return result


ROUNDS_MAX = 8  # 剪定→回復を回すラウンド数の上限
ROUNDS_FILE = "rounds.json"  # ラウンドごとの記録の保存先（out_dir の直下）


# {"責務":{"prune_rounds":"剪定→回復を複数ラウンド繰り返し、ラウンドごとの割合と損失を記録する（op: prune_rounds）"},
#  "処理":["ratios（非減少の割合の列・1 から 8 個）・recover_steps・dataset を検査する","ラウンドごとに、前のラウンドの派生（最初は正本）を入力に recover_after_prune を呼ぶ（回復後の重みを保存する）","割合・0 の割合・回復の前後の損失を行にして貯める","rounds.json に全ラウンドの記録を書く"],
#  "引数":{"req":"model_dir・out_dir・dataset・ratios（累積の目標の割合の列）・recover_steps（既定 0）・device"},
#  "戻り値":{"rounds":"ラウンドごとの行（round・ratio・zero_fraction・loss_before・loss_after・recover_steps・out_dir）","final_dir":"最後のラウンドの派生","final_zero_fraction":"最後の 0 の割合"},
#  "エラー":{"ValueError":"ratios が不正（空・多すぎ・減少・範囲外）、dataset が無い、recover_steps が不正な時"},
#  "副作用":{"ファイル":"out_dir/round-N に各ラウンドの派生、out_dir/rounds.json に記録を書く。正本は変えない"},
#  "補足":["割合は累積の目標（すでに 0 の重みも数える）なので、非減少の列だけを許す","密な保存で回すため sparse は指定できない","単発の剪定と回復は prune_recover、割合の掃引は tools/cloud/prune_sweep.py を使う"]}
def prune_rounds(req):
    ratios = req.get("ratios")
    if not isinstance(ratios, list) or not 1 <= len(ratios) <= ROUNDS_MAX:
        raise ValueError(f"ratios は 1 から {ROUNDS_MAX} 個の数の列にしてください")
    prev = 0.0
    for r in ratios:
        if isinstance(r, bool) or not isinstance(r, (int, float)) or not 0 < r <= RATIO_MAX or r < prev:
            raise ValueError(f"ratios は 0 より大きく {RATIO_MAX} 以下の非減少の数の列にしてください")
        prev = r
    if req.get("sparse"):
        raise ValueError("prune_rounds は密な保存だけを使います（sparse は指定できません）")
    src, out = quantize._need(req, "model_dir"), quantize._need(req, "out_dir")
    if os.path.realpath(src) == os.path.realpath(out):
        raise ValueError("派生の出力先は正本と別のフォルダにしてください（正本を消さないため）")
    rows, cur = [], src
    for i, r in enumerate(ratios, start=1):
        dst = os.path.join(out, f"round-{i}")
        sub = {k: v for k, v in req.items() if k not in ("ratios", "out_dir", "model_dir")}
        sub.update({"model_dir": cur, "out_dir": dst, "ratio": r, "save_recovered": True})
        res = recover_after_prune(sub)
        with open(os.path.join(dst, quantize.RECORD), encoding="utf-8") as f:
            zero_fraction = json.load(f)["zero_fraction"]
        rows.append({"round": i, "ratio": float(r), "zero_fraction": zero_fraction,
                     "loss_before": res["loss_before"], "loss_after": res["loss_after"],
                     "recover_steps": res["recover_steps"], "out_dir": dst})
        cur = dst
    atomic_io.atomic_write_json(os.path.join(out, ROUNDS_FILE), {"rounds": rows}, ensure_ascii=False, indent=2,
                                sort_keys=True)
    return {"rounds": rows, "final_dir": cur, "final_zero_fraction": rows[-1]["zero_fraction"]}
