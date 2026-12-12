# 学習率の探索（U261）。同じデータ・同じ種・同じ反復数で学習率を変えて学習し、検証の損失と perplexity の表を作る。
# {"責務":{"module":"学習率の候補ごとに学習し、検証の損失の小さい順に並べ、最良の成果物を残す"},
#  "処理":["候補の学習率を検査する（0 より大きく 1 未満、最大 6 個）","候補ごとに学習の入力を作り、学習する","検証の損失と perplexity の表を作る","最良の候補を out_dir/best に残す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"out_dir の下に候補ごとのフォルダと best を書く"}}
import os
import time

import trainer

MAX_CANDIDATES = 6
MAX_STEPS = 500
MAX_RUNGS = 4  # 段階（rung）の最大数。各段階で候補の半分を打ち切る
_now = time.monotonic  # 時間枠の判定に使う時計（試験で差し替える）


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


def _rung_steps(steps, rungs):
    # {"責務":{"_rung_steps":"段階ごとの反復数を返す（最後は steps、前は半分ずつ小さくする）"},"引数":{"steps":"最終の反復数","rungs":"段階の数"},"戻り値":{"steps_list":"段階ごとの反復数の列（小さい順）"}}
    out = []
    for k in range(rungs):
        out.append(max(1, steps // (2 ** (rungs - 1 - k))))
    return out


def lr_search(req):
    # {"責務":{"lr_search":"学習率の候補を同じ条件で学習し、検証の損失の表と最良の成果物を返す（op: lr_search）。rungs を 2 以上にすると、段階ごとに候補の半分を打ち切る（早期終了）"},
    #  "処理":["候補・反復数・段階数を検査する","段階ごとに生存候補を学習し、検証の損失の小さい半分だけを次の段階へ残す","最終段階の生存候補のうち検証の損失が最小のものを best に残す"],
    #  "引数":{"req":"dataset・out_dir・lrs（候補）・steps（既定 200、最大 500）・rungs（段階の数、既定 1、最大 4）と学習の設定（arch など）"},
    #  "戻り値":{"table":"候補ごとの（lr・検証の損失・perplexity・学習した反復数・打ち切りか）の列（生存を先、損失の小さい順）","best_lr":"最良の学習率","best_dir":"最良の成果物のフォルダ"},
    #  "エラー":{"InputError":"候補・反復数・段階数・入力が不正な時"}}
    # 補足: deadline_seconds（正の数、省略可）を指定すると、開始からその秒数を過ぎた時点で、次の試行へ進まず止める（U662）。
    #  最初の 1 試行は必ず終える。止めた時は、ここまでに終えた試行から最良を選び、stopped_by_deadline を true にして返す
    lrs = _candidates(req)
    deadline = req.get("deadline_seconds")
    if deadline is not None and (isinstance(deadline, bool) or not isinstance(deadline, (int, float)) or not deadline > 0):
        raise trainer.InputError("deadline_seconds は 0 より大きい数にしてください")
    started = _now()
    timed_out = False
    steps = req.get("steps", 200)
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= MAX_STEPS:
        raise trainer.InputError(f"steps は 1 から {MAX_STEPS} の整数にしてください")
    rungs = req.get("rungs", 1)
    if isinstance(rungs, bool) or not isinstance(rungs, int) or not 1 <= rungs <= MAX_RUNGS:
        raise trainer.InputError(f"rungs は 1 から {MAX_RUNGS} の整数にしてください")
    dataset = trainer.need_str(req, "dataset")
    out_dir = trainer.need_str(req, "out_dir")
    base = {k: v for k, v in req.items() if k not in ("lrs", "steps", "rungs", "dataset", "out_dir", "deadline_seconds")}
    rung_list = _rung_steps(steps, rungs)
    alive = list(lrs)
    last = {}  # 学習率ごとの最後に学習した結果
    for k, rung in enumerate(rung_list):
        results = []
        for lr in alive:
            if deadline is not None and last and _now() - started >= deadline:
                timed_out = True  # 時間枠の終わり。ここまでの結果で止める
                break
            trial = os.path.join(out_dir, f"lr-{lr:g}")
            res = trainer.train({**base, "dataset": dataset, "out_dir": trial, "lr": lr, "steps": rung})
            row = {"lr": lr, "valid_loss": res["valid_loss"], "perplexity": res["valid_perplexity"],
                   "out_dir": trial, "steps_trained": rung}
            last[lr] = row
            results.append(row)
        if timed_out:
            break
        results.sort(key=lambda r: (r["valid_loss"], r["lr"]))  # 同じ損失なら小さい学習率を先に
        if k < len(rung_list) - 1:
            keep = max(1, (len(results) + 1) // 2)  # 半分（切り上げ）を次の段階へ残す
            alive = [r["lr"] for r in results[:keep]]
    if timed_out:
        alive = list(last)  # 途中で止めた時は、終えた試行すべてを同列の候補として最良を選ぶ
    final = [last[lr] for lr in alive]
    final.sort(key=lambda r: (r["valid_loss"], r["lr"]))
    best = final[0]
    best_dir = os.path.join(out_dir, "best")
    import shutil
    if os.path.isdir(best_dir):
        shutil.rmtree(best_dir)
    shutil.copytree(best["out_dir"], best_dir)
    survivors = set(alive)
    rows = sorted(last.values(), key=lambda r: (r["lr"] not in survivors, r["valid_loss"], r["lr"]))
    table = [{"lr": r["lr"], "valid_loss": r["valid_loss"], "perplexity": r["perplexity"],
              "steps_trained": r["steps_trained"], "stopped_early": r["lr"] not in survivors} for r in rows]
    return {"table": table, "best_lr": best["lr"], "best_dir": best_dir, "stopped_by_deadline": timed_out}
