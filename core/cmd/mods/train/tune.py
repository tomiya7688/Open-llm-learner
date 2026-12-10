# 学習率の探索（U261）。同じデータ・同じ種・同じ反復数で学習率を変えて学習し、検証の損失と perplexity の表を作る。
# {"責務":{"module":"学習率の候補ごとに学習し、検証の損失の小さい順に並べ、最良の成果物を残す"},
#  "処理":["候補の学習率を検査する（0 より大きく 1 未満、最大 6 個）","候補ごとに学習の入力を作り、学習する","検証の損失と perplexity の表を作る","最良の候補を out_dir/best に残す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"out_dir の下に候補ごとのフォルダと best を書く"}}
import os

import trainer

MAX_CANDIDATES = 6
MAX_STEPS = 500


def _candidates(req):
    # {"責務":{"_candidates":"学習率の候補の列を検査して返す"},"引数":{"req":"lrs（数の列）"},"戻り値":{"lrs":"検査済みの学習率の列"},"エラー":{"InputError":"候補が空・多すぎ・範囲外の時"}}
    lrs = req.get("lrs")
    if not isinstance(lrs, list) or not 1 <= len(lrs) <= MAX_CANDIDATES:
        raise trainer.InputError(f"lrs は 1 から {MAX_CANDIDATES} 個の数の配列にしてください")
    out = []
    for lr in lrs:
        if isinstance(lr, bool) or not isinstance(lr, (int, float)) or not 0 < lr < 1:
            raise trainer.InputError("lrs の各値は 0 より大きく 1 未満の数にしてください")
        out.append(float(lr))
    if len(set(out)) != len(out):
        raise trainer.InputError("lrs に同じ値が重複しています")
    return out


def lr_search(req):
    # {"責務":{"lr_search":"学習率の候補を同じ条件で学習し、検証の損失の表と最良の成果物を返す（op: lr_search）"},
    #  "処理":["候補と反復数を検査する","候補ごとに学習し、検証の損失と perplexity を記録する","最も小さい検証の損失の候補を best に残す"],
    #  "引数":{"req":"dataset・out_dir・lrs（候補）・steps（既定 200、最大 500）と学習の設定（arch など）"},
    #  "戻り値":{"table":"候補ごとの（lr・検証の損失・perplexity）の列（損失の小さい順）","best_lr":"最良の学習率","best_dir":"最良の成果物のフォルダ"},
    #  "エラー":{"InputError":"候補・反復数・入力が不正な時"}}
    lrs = _candidates(req)
    steps = req.get("steps", 200)
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= MAX_STEPS:
        raise trainer.InputError(f"steps は 1 から {MAX_STEPS} の整数にしてください")
    dataset = trainer.need_str(req, "dataset")
    out_dir = trainer.need_str(req, "out_dir")
    base = {k: v for k, v in req.items() if k not in ("lrs", "steps", "dataset", "out_dir")}
    rows = []
    for lr in lrs:
        trial = os.path.join(out_dir, f"lr-{lr:g}")
        res = trainer.train({**base, "dataset": dataset, "out_dir": trial, "lr": lr, "steps": steps})
        rows.append({"lr": lr, "valid_loss": res["valid_loss"], "perplexity": res["valid_perplexity"],
                     "out_dir": trial})
    rows.sort(key=lambda r: (r["valid_loss"], r["lr"]))  # 同じ損失なら小さい学習率を先に
    best = rows[0]
    best_dir = os.path.join(out_dir, "best")
    import shutil
    if os.path.isdir(best_dir):
        shutil.rmtree(best_dir)
    shutil.copytree(best["out_dir"], best_dir)
    table = [{k: r[k] for k in ("lr", "valid_loss", "perplexity")} for r in rows]
    return {"table": table, "best_lr": best["lr"], "best_dir": best_dir}
