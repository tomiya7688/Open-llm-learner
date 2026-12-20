# 学習の資源の設定（U400）。PC を使う人の作業を邪魔しないよう、CPU・優先度・RAM・一時停止を扱う。
# {"責務":{"module":"スレッド数と優先度の適用、RAM 上限の見積もり検査、一時停止の印の確認"}}
import os

import cpu_thread_budget
import priority_nice


# {"責務":{"apply_limits":"スレッド数の上限と、プロセス優先度の引き下げを適用する"},
#  "処理":["threads が 1 以上なら torch.set_num_threads を呼ぶ","nice が 1 以上なら os.nice で増やす。失敗は例外にせず記録する"],
#  "引数":{"cfg":"学習設定（threads と nice を読む）"},
#  "戻り値":{"result":"threads_applied・nice_applied・warnings を持つ辞書"},
#  "副作用":"プロセス全体のスレッド数と優先度が変わる","エラー":"優先度の失敗は warnings に残し、学習は止めない"}
def apply_limits(cfg):
    result = {"threads_applied": 0, "nice_applied": 0, "warnings": []}
    threads = cfg.get("threads", 0)
    if threads:
        try:
            import torch
            torch.set_num_threads(threads)
            result["threads_applied"] = threads
        except Exception as e:  # スレッド数が変えられなくても学習は続ける
            result["warnings"].append(f"threads を適用できませんでした: {e}")
    nice = cfg.get("nice", 0)
    if nice:
        try:
            os.nice(nice)  # 値を増やす（優先度を下げる）。減らす方向は権限が要るため扱わない
            result["nice_applied"] = nice
        except (OSError, AttributeError) as e:  # Windows など nice が無い環境も含む
            result["warnings"].append(f"nice を適用できませんでした: {e}")
    return result


# {"責務":{"clamp_parallel":"並列数の指定を、1 以上・論理コア数以下・上限以下の実際の値に丸める（U931）"},
#  "処理":["requested が None なら None を返す（指定が無い時は呼び出し側が既定のまま進める）","指定を 1 以上にする（0 や負は 1）","論理コア数（1 未満なら 1）を超えたらコア数に丸める","limit が 1 以上なら、それを超えたら上限に丸める（上限を優先）"],
#  "引数":{"requested":"指定された並列数（None で指定なし）","cores":"論理コア数","limit":"資源方式の上限（0 以下は上限なし）"},
#  "戻り値":{"value":"実際に使う並列数（1 以上）。指定が無ければ None"},
#  "補足":"範囲外は拒否せず丸める。実際の値は学習の結果（limits.parallel_applied）に返す"}
def clamp_parallel(requested, cores, limit=0):
    if requested is None:
        return None
    value = max(1, int(requested))
    value = min(value, max(1, int(cores)))
    if limit >= 1:
        value = min(value, int(limit))
    return value


# {"責務":{"apply_parallel":"並列数を torch のスレッド数へ合わせる（U931）"},
#  "処理":["torch.set_num_threads を呼ぶ","失敗は例外にせず 0 を返す（学習は続ける）"],
#  "引数":{"n":"clamp_parallel で丸めた並列数（1 以上）"},
#  "戻り値":{"applied":"合わせた数。合わせられなければ 0"},
#  "副作用":{"プロセス":"torch のスレッド数を変える"}}
def apply_parallel(n):
    try:
        import torch
        torch.set_num_threads(n)
        return n
    except Exception:  # スレッド数が変えられなくても学習は続ける（呼び出し側が警告にする）
        return 0


# {"責務":{"default_pause_file":"停止の印（pause_file）の既定の置き場所を返す（U557）。利用者ごとのフォルダの中の固定名"},
#  "処理":["XDG_STATE_HOME があればその下、無ければ ~/.local/state の下に open-llm-learner/pause.flag を作る","ホームが取れない時は一時フォルダの下に置く"],
#  "戻り値":{"path":"既定の印のパス（空文字にはしない）"},
#  "補足":"パスを返すだけで、フォルダや印は作らない。印は学習の一時停止と idle_window が作る・消す"}
def default_pause_file():
    base = os.environ.get("XDG_STATE_HOME", "")
    if not base:
        try:
            base = os.path.join(os.path.expanduser("~"), ".local", "state")
        except (RuntimeError, KeyError):  # ホームが無い環境では一時フォルダを使う
            import tempfile
            base = tempfile.gettempdir()
    return os.path.join(base, "open-llm-learner", "pause.flag")


# {"責務":{"pause_requested":"一時停止の印のファイルがあるかを返す"},
#  "引数":{"path":"印のファイルのパス（空文字は印を使わない）"},"戻り値":{"requested":"印があれば True"}}
def pause_requested(path):
    return bool(path) and os.path.exists(path)


# {"責務":{"check_ram_limit":"RAM の上限の目安に学習が収まるかを hardware の見積もりで確かめる"},
#  "処理":["上限が 0 なら通す","RAM を上限に差し替えた機器情報で check_fits を呼ぶ（CPU 扱い）"],
#  "引数":{"cfg":"学習設定（ram_limit_mb を読む）","hw":"detect の結果の形"},
#  "戻り値":{"ok_reason":"(収まるか, 理由または None)"}}
def check_ram_limit(cfg, hw):
    limit = cfg.get("ram_limit_mb", 0)
    if not limit:
        return True, None
    import hardware
    limited = dict(hw, ram_bytes=limit * 2**20, vram_bytes=0)
    ok, reason = hardware.check_fits(dict(cfg, device="cpu"), limited)
    return ok, (None if ok else "RAM の上限（ram_limit_mb）を超える見込みです: " + reason)


# {"責務":{"compute_spare":"他のプロセスの CPU・RAM の空きから、threads と ram_limit_mb の上限を決め直す純関数（U514）"},
#  "処理":["空きコア数 = コア数 - 他のプロセスのコア数相当（負は 0）","threads = max(1, floor(空きコア数 × 割合))","ram_limit_mb = floor(空き RAM × 割合 / 2^20)","空きコアが 0、または ram_limit_mb が min_ram_mb 未満なら waiting を真にして理由を付ける"],
#  "引数":{"cores":"コア数（0 以下は取れない扱い）","busy_cores":"他のプロセスが使っているコア数相当","free_ram_bytes":"他のプロセスが使っていない RAM のバイト数（0 以下は取れない扱い）","cpu_ratio":"CPU の余裕の割合（0 より大きく 1 以下）","ram_ratio":"RAM の余裕の割合（0 より大きく 1 以下）","min_ram_mb":"これ未満なら待機にする RAM の下限（MiB）"},
#  "戻り値":{"spare":"threads・ram_limit_mb・waiting・reason を持つ辞書。取れない値は 0（変えない）"},
#  "副作用":"なし（純関数）","エラー":"割合が範囲外・数でない時は ValueError",
#  "補足":"値が取れない（0）時は threads・ram_limit_mb とも 0 を返し、apply_limits と check_ram_limit は何も変えない"}
def compute_spare(cores, busy_cores, free_ram_bytes, cpu_ratio=0.8, ram_ratio=0.8, min_ram_mb=0):
    for name, ratio in (("cpu_ratio", cpu_ratio), ("ram_ratio", ram_ratio)):
        if isinstance(ratio, bool) or not isinstance(ratio, (int, float)) or not 0 < ratio <= 1:
            raise ValueError(f"{name} は 0 より大きく 1 以下の数にしてください")
    spare = {"threads": 0, "ram_limit_mb": 0, "waiting": False, "reason": None}
    reasons = []
    if cores and cores > 0:
        free_cores = max(0.0, cores - max(0.0, busy_cores or 0))
        if free_cores <= 0:
            reasons.append("空きコアがありません")
        spare["threads"] = max(1, int(free_cores * cpu_ratio))
    if free_ram_bytes and free_ram_bytes > 0:
        spare["ram_limit_mb"] = int(free_ram_bytes * ram_ratio) // 2**20
        if spare["ram_limit_mb"] < min_ram_mb:
            reasons.append("空き RAM が下限（min_ram_mb）に届きません")
    if reasons:
        spare["waiting"] = True
        spare["reason"] = "、".join(reasons)
    return spare


# {"責務":{"apply_spare_to_cfg":"余った資源の計算結果を学習設定へ重ねる（apply_limits・check_ram_limit に渡せる形にする。U514）"},
#  "処理":["待機の時は設定をそのまま返す","threads と ram_limit_mb は、設定に 0 でない値がある時は小さい方（利用者の上限を超えない）","計算が 0（取れない）の項目は設定を変えない"],
#  "引数":{"cfg":"学習設定（変更しない）","spare":"compute_spare の結果"},"戻り値":{"new_cfg":"threads・ram_limit_mb を決め直した新しい設定の辞書"},
#  "副作用":"なし（cfg は書き換えない）"}
def apply_spare_to_cfg(cfg, spare):
    new_cfg = dict(cfg)
    if spare.get("waiting"):
        return new_cfg
    for key in ("threads", "ram_limit_mb"):
        value = spare.get(key, 0)
        if not value:
            continue
        old = cfg.get(key, 0)
        new_cfg[key] = min(old, value) if old else value
    return new_cfg


# {"責務":{"apply_headroom_to_cfg":"余力の判定（headroom.decide_headroom の結果）を学習設定へ重ねる（U572）"},
#  "処理":["pause・stop の時は threads を変えず headroom_action・headroom_reason を付けて返す（学習側が止める）","それ以外は threads だけを spare 形式にして apply_spare_to_cfg に渡す（利用者の上限を超えない）","parallel は cfg の headroom_parallel に入れる"],
#  "引数":{"cfg":"学習設定（変更しない）","decision":"decide_headroom の結果"},"戻り値":{"new_cfg":"新しい設定の辞書"},
#  "副作用":"なし（cfg は書き換えない）","補足":"学習への反映（trainer.py）は次の単位。ここでは設定に印を重ねるだけ"}
def apply_headroom_to_cfg(cfg, decision):
    halted = decision.get("action") in ("pause", "stop")
    spare = {"threads": decision.get("threads", 0), "ram_limit_mb": 0, "waiting": halted, "reason": decision.get("reason")}
    new_cfg = apply_spare_to_cfg(cfg, spare)
    new_cfg["headroom_action"] = decision.get("action", "run")
    new_cfg["headroom_reason"] = decision.get("reason")
    if not halted and decision.get("parallel"):
        new_cfg["headroom_parallel"] = decision["parallel"]
    return new_cfg


# {"責務":{"has_nice_privilege":"負の nice 値（優先度「高」）を OS に頼んでよい権限があるかを返す（W03）"},
#  "処理":["os.geteuid が無い環境（Windows など）は権限なしとみなす","実効ユーザーが 0（root）なら権限ありとみなす","それ以外は権限なし"],
#  "戻り値":{"allowed":"権限があれば True"},
#  "副作用":"なし",
#  "補足":"権限の判断は呼び出し側（budget_cfg）の責務。ここでは実効ユーザーの ID だけを見る。権限が無いのに os.nice を負の値で呼ぶと失敗するため、先に弾く"}
def has_nice_privilege():
    geteuid = getattr(os, "geteuid", None)
    if geteuid is None:  # Windows など、実効ユーザーの概念が無い環境
        return False
    return geteuid() == 0


# {"責務":{"budget_cfg":"要求の cpu_percent と priority から、スレッド数と nice 値を決めて学習設定へ重ねる（W03）"},
#  "処理":["cpu_percent が無ければ threads は変えない。あれば cpu_thread_budget.thread_count でコア数から決める","priority が無ければ nice は変えない。あれば priority_nice.nice_for で nice 値を決める","nice 値が負（高）で権限が無ければ nice を 0 に戻し、警告を一件残す（学習は続ける）"],
#  "引数":{"cfg":"学習設定（変更しない）","req":"要求の辞書。cpu_percent（1 から 100 の整数）と priority（\"低\"・\"標準\"・\"高\"）を任意で読む","cores":"論理コア数（1 以上の整数）","privileged":"負の nice 値を使ってよいかの判断。None なら has_nice_privilege の結果を使う"},
#  "戻り値":{"(new_cfg, warnings)":"new_cfg は threads と nice を重ねた新しい設定。warnings は警告の文字列のリスト（無ければ空）"},
#  "副作用":"なし（cfg は書き換えない。os.nice は呼ばない）",
#  "エラー":"cpu_percent・priority の値が不正な時は ValueError（thread_count・nice_for のもの）。権限の不足は例外にせず警告にする",
#  "補足":["指定が無い時は cfg をそのまま返し、既定の挙動（スレッド数の変更なし、nice 0）を保つ","権限の判断は呼び出し側の責務。負の nice 値を OS に頼む前に、ここで権限を確かめる"]}
def budget_cfg(cfg, req, cores, privileged=None):
    new_cfg = dict(cfg)
    warnings = []
    percent = req.get("cpu_percent")
    if percent is not None:
        new_cfg["threads"] = cpu_thread_budget.thread_count(cores, percent)
    level = req.get("priority")
    if level is not None:
        nice = priority_nice.nice_for(level)
        if privileged is None:
            privileged = has_nice_privilege()
        if nice < 0 and not privileged:
            # 負の nice 値は権限が無いと失敗するため、頼まずに通常の優先度で続ける
            warnings.append("優先度「高」は権限が無いため適用しません（標準のまま続けます）")
            nice = 0
        new_cfg["nice"] = nice
    return new_cfg, warnings
