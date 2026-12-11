# 容量の再配分（Capacity Recycling。U525）。枝刈りで空いた構造へ新しい容量を再配分し、重点学習の後に rollback か accept を判定する。
# 設計: docs/design/capacity-recycling.md の「基本 Cycle」。判定（decide）は純関数で、入出力は run_cycle に集める。
import os
import shutil

import atomic_io
import prune
import quantize

REINIT_STD = 0.02  # 空いたチャネルへ入れる新しい重みの標準偏差
FOCUS_MAX_STEPS = 1000  # 重点学習の step の上限
FOCUS_LR = 1e-3  # 重点学習の学習率
VALID_FRACTION = 0.1  # データ末尾のうち、損失の測定にだけ使う割合
MAX_REGRESSION = 0.05  # 既定: 旧データの損失の悪化をこの値まで許す
MIN_GAIN = 0.0  # 既定: 新データの損失の改善がこの値以上なら良しとする


# {"責務":{"decide":"サイクルの結果から accept か rollback を決める純関数。旧データの悪化が許容内で、新データが改善した時だけ accept"},
#  "処理":["旧データの損失の増え（after - before）を求める","増えが max_regression を超えるか、非有限なら rollback","新データの損失の減り（before - after）が min_gain 未満なら rollback","それ以外は accept"],
#  "引数":{"old_before":"サイクル前の旧データの損失","old_after":"重点学習後の旧データの損失","new_before":"サイクル前（枝刈り直後）の新データの損失","new_after":"重点学習後の新データの損失","max_regression":"旧データの悪化の許容","min_gain":"新データの改善の最小"},
#  "戻り値":{"verdict":"'accept' か 'rollback'","reason":"理由の短い文字列"},
#  "補足":["副作用なし。同じ入力は同じ結果になる"]}
def decide(old_before, old_after, new_before, new_after, max_regression=MAX_REGRESSION, min_gain=MIN_GAIN):
    import math
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (old_before, old_after, new_before, new_after)):
        return {"verdict": "rollback", "reason": "損失が有限ではありません"}
    if old_after - old_before > max_regression:
        return {"verdict": "rollback", "reason": "旧データの損失が許容を超えて悪化しました"}
    if new_before - new_after < min_gain:
        return {"verdict": "rollback", "reason": "新データの損失が十分に改善しませんでした"}
    return {"verdict": "accept", "reason": "旧データの悪化は許容内で、新データが改善しました"}


# {"責務":{"reinit_freed":"枝刈りで空いたチャネル（行がすべて 0 で、次の層の列も 0）に新しい重みを入れる。次の層の列は 0 のままにして、関数を変えない"},
#  "処理":["FFN の組ごとに、行の大きさと次の層の列の大きさが 0 のチャネルを探す","そのチャネルの行を、種を固定した正規乱数（標準偏差 std）で埋める","バイアスと次の層の列は 0 のまま残す"],
#  "引数":{"state":"名前からテンソルへの辞書（複製を書き換える）","seed":"乱数の種","std":"新しい重みの標準偏差"},
#  "戻り値":{"state":"再配分後の辞書","reinit_channels":"新しい重みを入れたチャネルの数"},
#  "補足":["次の層の列が 0 なので、再配分の直後は出力が変わらない（勾配で育つ）"]}
def reinit_freed(state, seed=0, std=REINIT_STD):
    import torch
    gen = torch.Generator().manual_seed(seed)
    out, count = dict(state), 0
    for g in prune._ffn_groups(state):
        rows_zero = sum(state[n].float().abs().sum(dim=1) for n in g["rows"]) == 0
        cols_zero = state[g["down"]].float().abs().sum(dim=0) == 0
        free = (rows_zero & cols_zero).nonzero().flatten()
        if free.numel() == 0:
            continue
        for n in g["rows"]:
            w = state[n].clone()
            w[free] = torch.randn(free.numel(), w.shape[1], generator=gen, dtype=torch.float32).to(w.dtype) * std
            out[n] = w
        count += int(free.numel())
    return {"state": out, "reinit_channels": count}


# {"責務":{"_tokens":"データをトークンにし、学習用と検証用（末尾）に分ける"},
#  "引数":{"trainer":"trainer モジュール","req":"入力（データの種類の指定を含む）","path":"データのパス","merges":"BPE の併合","cfg":"設定"},
#  "戻り値":{"split":"(学習用, 検証用)"},"エラー":{"ValueError":"データが短すぎる時"}}
def _tokens(trainer, req, path, merges, cfg):
    raw = trainer.load_tokens(path, trainer.dataset_kinds(req))
    tokens = trainer.encode_bpe(raw, merges, cfg.get("pre_tokenizer", "none"))
    n_valid = max(1, int(len(tokens) * VALID_FRACTION))
    tr, va = tokens[:-n_valid], tokens[-n_valid:]
    if len(tr) <= cfg["context"] + 1 or len(va) <= cfg["context"] + 1:
        raise ValueError("データが短すぎます（context より長いデータにしてください）")
    return tr, va


# {"責務":{"run_cycle":"基本 Cycle を一回まわす（構造化の枝刈り、再配分、重点学習、評価、accept か rollback）"},
#  "処理":["入力（ratio・focus_steps・許容）を検査する","structured_prune で out_dir に派生を作る","空いたチャネルへ新しい重みを入れる","新データ（無ければ旧データ）で focus_steps だけ重点学習する","旧データと新データの損失を測り、decide で判定する","accept なら重みを out_dir に保存、rollback なら out_dir を消して正本を残す"],
#  "引数":{"req":"model_dir・out_dir・dataset（旧データ）・任意で new_dataset・ratio（既定 0.3）・focus_steps（既定 20）・seed・device・max_regression・min_gain"},
#  "戻り値":{"verdict":"accept か rollback","reason":"理由","reinit_channels":"再配分したチャネル数","old_before":"旧データの損失（サイクル前）","old_after":"旧データの損失（後）","new_before":"新データの損失（再配分直後）","new_after":"新データの損失（後）"},
#  "エラー":{"ValueError":"入力が不正な時、データが短すぎる時"},
#  "副作用":{"ファイル":"accept の時だけ out_dir に成果物を残す。正本は変えない"}}
def run_cycle(req):
    import torch
    import torch.nn.functional as F
    import trainer

    steps = req.get("focus_steps", 20)
    if isinstance(steps, bool) or not isinstance(steps, int) or not 0 <= steps <= FOCUS_MAX_STEPS:
        raise ValueError(f"focus_steps は 0 以上 {FOCUS_MAX_STEPS} 以下の整数で指定してください")
    dataset = req.get("dataset")
    if not isinstance(dataset, str) or not dataset:
        raise ValueError("run_cycle には dataset（旧データ）が必要です")
    new_set = req.get("new_dataset") or dataset
    seed = req.get("seed", 0)
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed は整数で指定してください")
    src, dst = quantize._need(req, "model_dir"), quantize._need(req, "out_dir")
    device = trainer.pick_device(req.get("device", "cpu"))

    # 枝刈り前の旧データの損失（回帰の基準）
    model0, cfg, merges = trainer.load_model(src, device)
    ctx, size = cfg["context"], cfg["batch_size"]
    _, old_va = _tokens(trainer, req, dataset, merges, cfg)
    new_tr, new_va = _tokens(trainer, req, new_set, merges, cfg)
    old_before = float(trainer.evaluate_loss(model0, old_va, ctx, size, device))

    # 構造化の枝刈り（派生を dst に作る。dataset は渡さず、重複した評価をしない）
    prune.structured_prune({k: v for k, v in req.items() if k in ("model_dir", "out_dir", "ratio")})
    created = True
    try:
        weights = os.path.join(dst, quantize.WEIGHTS)
        state = torch.load(weights, map_location="cpu", weights_only=True)
        re = reinit_freed(state, seed)
        atomic_io.atomic_torch_save(re["state"], weights)
        model, _, _ = trainer.load_model(dst, device)
        new_before = float(trainer.evaluate_loss(model, new_va, ctx, size, device))

        # 重点学習（再配分したチャネルも含め、全体を更新する）
        opt = trainer.make_optimizer(list(model.parameters()), {"method": "adamw", "lr": FOCUS_LR})
        gen = torch.Generator().manual_seed(seed)
        model.train()
        for _ in range(steps):
            x, y = trainer.batch(new_tr, ctx, size, gen)
            x, y = x.to(device), y.to(device)
            opt.zero_grad(set_to_none=True)
            logits = model(x)
            F.cross_entropy(logits.float().reshape(-1, logits.shape[-1]), y.reshape(-1)).backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        model.eval()
        old_after = float(trainer.evaluate_loss(model, old_va, ctx, size, device))
        new_after = float(trainer.evaluate_loss(model, new_va, ctx, size, device))
        verdict = decide(old_before, old_after, new_before, new_after,
                         req.get("max_regression", MAX_REGRESSION), req.get("min_gain", MIN_GAIN))
        if verdict["verdict"] == "accept":
            atomic_io.atomic_torch_save({k: v.detach().cpu() for k, v in model.state_dict().items()}, weights)
            created = False
    finally:
        if created:  # rollback（または失敗）: 派生を消して正本だけを残す
            shutil.rmtree(dst, ignore_errors=True)
    return {**verdict, "reinit_channels": re["reinit_channels"], "old_before": old_before, "old_after": old_after,
            "new_before": new_before, "new_after": new_after, "focus_steps": steps}
