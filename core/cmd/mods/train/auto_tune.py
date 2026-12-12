# 学習画面の「自動」調整（U570）。機器の判定と時間枠から、学習率の候補・反復数・段階数を決めて lr_search を呼ぶ。
# {"責務":{"module":"機器の判定（profile_defaults）と 1 ステップの時間（timing）から、学習率の候補と試行の上限を決め、tune.lr_search を呼ぶ"},
#  "処理":["plan: 候補・反復数・段階数を、時間枠に収まるように決める純粋関数","auto_tune_op: 機器と時間を取り、plan の結果で lr_search を呼ぶ（op: auto_tune）"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"lr_search が out_dir の下に候補ごとのフォルダと best を書く。利用者の資源の値は保存しない"},
#  "補足":"tune.lr_search は変更せず呼ぶだけ。機器・時間が取れない時は、小さい規模の既定の候補と小さい反復数に戻し、その旨を notes に返す"}
import time

import tune

SMALL_LRS = [0.001, 0.003, 0.01]  # 小さい規模（一般の人の機器）の既定の候補
LARGE_LRS = [0.0003, 0.001, 0.003, 0.01]  # 余裕のある機器（類型 A・D・H・I）の候補
LARGE_TYPES = ("A", "D", "H", "I")
DEFAULT_BUDGET_SECONDS = 600  # 時間枠の既定（10 分）
MIN_BUDGET_SECONDS = 10
MAX_BUDGET_SECONDS = 86400
SAFETY = 0.8  # 見積もりに掛ける余裕。時間枠の 8 割までを使う
TRIAL_OVERHEAD_SECONDS = 1.0  # 1 試行ごとの読込・検証・保存の見積もり（初期値・未確定）
MIN_STEPS = 10
FALLBACK_STEPS = 40  # 時間が測れない時の反復数


# {"責務":{"trial_cost":"lr_search が学習する延べ反復数と試行数を、候補数・最終反復数・段階数から数える"},
#  "処理":["段階ごとの反復数は tune._rung_steps と同じ","生存候補は段階ごとに半分（切り上げ）にする"],
#  "引数":{"n":"候補数","steps":"最終の反復数","rungs":"段階数"},"戻り値":{"result":"(延べ反復数, 試行数)"}}
def trial_cost(n, steps, rungs):
    alive, total, trials = n, 0, 0
    for rung in tune._rung_steps(steps, rungs):
        total += alive * rung
        trials += alive
        alive = max(1, (alive + 1) // 2)
    return total, trials


# {"責務":{"plan":"機器の判定と 1 ステップの秒数と時間枠から、学習率の候補・反復数・段階数・見積もり時間を決める（純粋関数）"},
#  "処理":["機器の判定が無ければ小さい規模の候補にし、fallback を真にする","類型が A・D・H・I なら 4 候補、他は 3 候補","秒数が無ければ FALLBACK_STEPS を使う（時間の上限は守れないので estimated_seconds は None）","秒数があれば、見積もり（反復数×秒数＋試行ごとの余り）が時間枠×0.8 に収まる最大の反復数を探す","収まらない時は候補を減らし、1 候補でも MIN_STEPS が入らなければ feasible を偽にする"],
#  "引数":{"prof":"profile_defaults の result（無ければ None）","seconds_per_step":"1 ステップの秒数（無ければ None）","budget_seconds":"時間枠の秒数","max_steps":"反復数の希望の上限（tune.MAX_STEPS 以下）"},
#  "戻り値":{"result":"lrs・steps・rungs・trials・estimated_seconds・budget_seconds・fallback・feasible・notes（日本語の一覧）"}}
def plan(prof, seconds_per_step, budget_seconds, max_steps=200):
    notes = []
    fallback = False
    if not isinstance(prof, dict) or not isinstance(prof.get("type"), str):
        lrs = list(SMALL_LRS)
        fallback = True
        notes.append("機器の情報を取得できなかったため、小さい規模の既定の候補に戻しました")
    else:
        lrs = list(LARGE_LRS if prof["type"][:1] in LARGE_TYPES else SMALL_LRS)
    max_steps = max(MIN_STEPS, min(int(max_steps), tune.MAX_STEPS))
    usable = budget_seconds * SAFETY
    if not isinstance(seconds_per_step, (int, float)) or isinstance(seconds_per_step, bool) or seconds_per_step <= 0:
        fallback = True
        notes.append("時間を測れなかったため、小さい反復数（" + str(FALLBACK_STEPS) + "）で試します。時間枠は守れない場合があります")
        steps = min(FALLBACK_STEPS, max_steps)
        rungs = 2 if len(lrs) >= 3 else 1
        _, trials = trial_cost(len(lrs), steps, rungs)
        return {"lrs": lrs, "steps": steps, "rungs": rungs, "trials": trials, "estimated_seconds": None,
                "budget_seconds": budget_seconds, "fallback": fallback, "feasible": True, "notes": notes}
    n = len(lrs)
    while n >= 1:
        rungs = 2 if n >= 3 else 1
        best = 0
        for steps in range(max_steps, MIN_STEPS - 1, -1):  # 大きい反復数から、枠に収まる最初のものを取る
            total, trials = trial_cost(n, steps, rungs)
            if total * seconds_per_step + trials * TRIAL_OVERHEAD_SECONDS <= usable:
                best = steps
                break
        if best:
            total, trials = trial_cost(n, best, rungs)
            if n < len(lrs):
                notes.append("時間枠に収めるため、候補を " + str(len(lrs)) + " 個から " + str(n) + " 個に減らしました")
                start = (len(lrs) - n + 1) // 2  # 両端を外し、中央寄りを残す
                lrs = lrs[start:start + n]
            return {"lrs": lrs, "steps": best, "rungs": rungs, "trials": trials,
                    "estimated_seconds": total * seconds_per_step + trials * TRIAL_OVERHEAD_SECONDS,
                    "budget_seconds": budget_seconds, "fallback": fallback, "feasible": True, "notes": notes}
        n -= 1
    notes.append("時間枠が短すぎて、学習率の探索を 1 候補も行えません。時間枠を長くしてください")
    return {"lrs": [], "steps": 0, "rungs": 1, "trials": 0, "estimated_seconds": None,
            "budget_seconds": budget_seconds, "fallback": fallback, "feasible": False, "notes": notes}


# {"責務":{"_budget":"時間枠の秒数を検査して返す"},"引数":{"req":"budget_seconds（省略時は既定）"},"戻り値":{"seconds":"秒数（int または float）"},"エラー":{"InputError":"数でない・範囲外の時"}}
def _budget(req):
    import trainer
    b = req.get("budget_seconds", DEFAULT_BUDGET_SECONDS)
    if isinstance(b, bool) or not isinstance(b, (int, float)) or not MIN_BUDGET_SECONDS <= b <= MAX_BUDGET_SECONDS:
        trainer.fail(f"budget_seconds は {MIN_BUDGET_SECONDS} から {MAX_BUDGET_SECONDS} の数にしてください")
    return b


# {"責務":{"auto_tune_op":"機器と時間枠から学習率の候補と試行の上限を決め、lr_search を呼ぶ（op: auto_tune）"},
#  "処理":["時間枠を検査する","profile_defaults で機器を判定する（失敗は None にして続ける）","timing.measure_step_seconds で 1 ステップの時間を測る（失敗は None にして続ける）","plan で候補・反復数を決め、収まらなければ日本語で拒否する","tune.lr_search を呼び、使った時間を測って理由の文を作る"],
#  "引数":{"req":"dataset・out_dir・budget_seconds（既定 600）・steps（反復数の希望の上限、既定 200）と学習の設定（arch など）。lrs・rungs は無視して決め直す"},
#  "戻り値":{"result":"best_lr・best_dir・table・candidates・used_seconds・budget_seconds・fallback・notes・reason（日本語）"},
#  "副作用":{"ファイル":"lr_search が out_dir に書く。機器の情報・資源の値は保存しない"},"エラー":{"InputError":"入力の誤り・時間枠が短すぎる時"}}
def auto_tune_op(req):
    import trainer
    import timing
    import user_profile
    budget = _budget(req)
    trainer.need_str(req, "dataset")
    trainer.need_str(req, "out_dir")
    max_steps = req.get("steps", 200)
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or not 1 <= max_steps <= tune.MAX_STEPS:
        trainer.fail(f"steps は 1 から {tune.MAX_STEPS} の整数にしてください")
    try:
        prof = user_profile.profile_defaults({"intent": "none"})
    except Exception:  # 機器の判定の失敗は既定へ戻す（黙らず notes に残す）
        prof = None
    base = {k: v for k, v in req.items() if k not in ("lrs", "steps", "rungs", "budget_seconds")}
    try:
        sec = timing.measure_step_seconds({k: v for k, v in base.items() if k not in ("dataset", "out_dir")}, 3)
    except Exception:
        sec = None
    p = plan(prof, sec, budget, max_steps)
    if not p["feasible"]:
        trainer.fail("；".join(p["notes"]))
    started = time.perf_counter()
    res = tune.lr_search({**base, "lrs": p["lrs"], "steps": p["steps"], "rungs": p["rungs"],
                           "deadline_seconds": budget})  # 見積もりが外れても、時間枠の終わりで途中の結果を返して止める（U662）
    used = time.perf_counter() - started
    reason = (f"最良の学習率は {res['best_lr']:g} です。候補 {len(p['lrs'])} 個（{', '.join(format(x, 'g') for x in p['lrs'])}）を、"
              f"最大 {p['steps']} 反復・{p['rungs']} 段階で試し、時間は {used:.1f} 秒（時間枠 {budget:g} 秒）でした")
    return {"best_lr": res["best_lr"], "best_dir": res["best_dir"], "table": res["table"], "candidates": p["lrs"],
            "steps": p["steps"], "rungs": p["rungs"], "used_seconds": used, "budget_seconds": budget,
            "fallback": p["fallback"], "notes": p["notes"], "reason": reason,
            "stopped_by_deadline": bool(res.get("stopped_by_deadline"))}
