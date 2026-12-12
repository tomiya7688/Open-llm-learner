# 余力を残す実行の判定（U572）。余力率と時間帯から、学習のスレッド数・並列数・一時停止の可否を決める。
# {"責務":{"module":"余力率（CPU の空きコア・空き RAM）と時間帯の窓から、run・throttle・pause・stop を判定する純粋関数"},
#  "処理":["window_state: 窓の内外を返す","decide_headroom: 判定の本体"],
#  "副作用":"なし（時刻と余力は引数で受け取り、ファイル・OS は読まない）",
#  "補足":"学習への反映（trainer.py の stop_key・request_stop 周辺）は次の単位で行う。この単位は判定と resources.py からの呼び出しまで"}
import idle_window

PAUSE_CPU_RATIO = 0.05  # 空きコアの割合がこれ未満なら一時停止。初期値で実測の根拠は無い（未確定）
PAUSE_RAM_RATIO = 0.05  # 空き RAM の割合がこれ未満なら一時停止。初期値で実測の根拠は無い（未確定）
ACTIONS = ("run", "throttle", "pause", "stop")


# {"責務":{"window_state":"設定の時間帯・曜日の枠の中かを返す"},
#  "処理":["idle_enabled が偽、または窓が未設定なら常に中","idle_window_start・end があれば in_window、idle_schedule があれば in_schedule の両方を満たす時だけ中"],
#  "引数":{"cfg":"学習設定","now_minutes":"0 時からの分","weekday":"曜日（0=月曜。schedule がある時だけ使う）"},
#  "戻り値":{"inside":"中なら True"},"エラー":{"IdleWindowError":"窓の形式の誤り"}}
def window_state(cfg, now_minutes, weekday=None):
    if not cfg.get("idle_enabled", False):
        return True
    start, end = cfg.get("idle_window_start", ""), cfg.get("idle_window_end", "")
    if (start or end) and not (start and end):
        raise idle_window.IdleWindowError("idle_window_start と idle_window_end は両方指定してください")
    if start and not idle_window.in_window(now_minutes, start, end):
        return False
    schedule = cfg.get("idle_schedule")
    if schedule is not None:
        if weekday is None:
            raise idle_window.IdleWindowError("idle_schedule を使う時は weekday を渡してください")
        if not idle_window.in_schedule(now_minutes, weekday, schedule):
            return False
    return True


# {"責務":{"decide_headroom":"余力率と時間帯から、スレッド数・並列数・一時停止の可否を決める純粋関数（U572）"},
#  "処理":["窓の外なら stop（threads 0・parallel 0・pause 真。資源を返す）","上限 = busy_threads（0 ならコア数）。コアが取れない時は上限をそのまま使う","CPU 余力率 = 空きコア ÷ コア数。空きコアが 0 に近い（PAUSE_CPU_RATIO 未満）か、空き RAM 率が PAUSE_RAM_RATIO 未満なら pause","それ以外は threads = 上限 × 余力率 を切り捨て、1 以上・上限以下にする","parallel = 1 以上、max_parallel 以下、空きコア ÷ threads 以下","threads が上限に届かないか parallel が max_parallel に届かなければ throttle、そうでなければ run"],
#  "引数":{"cfg":"学習設定（idle_*・busy_threads・max_parallel を読む）","now_minutes":"0 時からの分","cores":"コア数（0 以下は取れない扱い）","busy_cores":"他のプロセスが使うコア数相当","free_ram_bytes":"空き RAM（0 以下は取れない扱い）","total_ram_bytes":"全 RAM（0 以下なら RAM 率は判定しない）","weekday":"曜日","max_parallel":"並列数の上限（既定は cfg の max_parallel、無ければ 1）"},
#  "戻り値":{"decision":"action（run・throttle・pause・stop）・threads・parallel・pause・cpu_ratio・ram_ratio・reason を持つ辞書"},
#  "副作用":"なし（純粋関数）","エラー":{"ValueError":"max_parallel・busy_threads が 1 以上（busy_threads は 0 以上）の整数でない時","IdleWindowError":"窓の誤り"},
#  "補足":"busy_threads の既定 0 は自動（コア数）。余力が十分でも上限を超えない。取れない値は安全側（変えない）に倒し、判定を止めない"}
def decide_headroom(cfg, now_minutes, cores=0, busy_cores=0, free_ram_bytes=0, total_ram_bytes=0, weekday=None, max_parallel=None):
    cap_cfg = cfg.get("busy_threads", 0)
    if isinstance(cap_cfg, bool) or not isinstance(cap_cfg, int) or cap_cfg < 0:
        raise ValueError("busy_threads は 0 以上の整数にしてください")
    mp = cfg.get("max_parallel", 1) if max_parallel is None else max_parallel
    if isinstance(mp, bool) or not isinstance(mp, int) or mp < 1:
        raise ValueError("max_parallel は 1 以上の整数にしてください")
    out = {"action": "run", "threads": 0, "parallel": 0, "pause": False, "cpu_ratio": None, "ram_ratio": None, "reason": None}
    if not window_state(cfg, now_minutes, weekday):
        out.update(action="stop", pause=True, reason="outside_window")
        return out
    have_cores = bool(cores) and cores > 0
    free_cores = max(0.0, cores - max(0.0, busy_cores or 0)) if have_cores else 0.0
    cap = cap_cfg or (int(cores) if have_cores else 1)
    cap = max(1, cap)
    if have_cores:
        out["cpu_ratio"] = free_cores / cores
    if free_ram_bytes and free_ram_bytes > 0 and total_ram_bytes and total_ram_bytes > 0:
        out["ram_ratio"] = min(1.0, free_ram_bytes / total_ram_bytes)
    if out["cpu_ratio"] is not None and out["cpu_ratio"] < PAUSE_CPU_RATIO:
        out.update(action="pause", pause=True, reason="no_cpu_headroom")
        return out
    if out["ram_ratio"] is not None and out["ram_ratio"] < PAUSE_RAM_RATIO:
        out.update(action="pause", pause=True, reason="no_ram_headroom")
        return out
    ratio = 1.0 if out["cpu_ratio"] is None else out["cpu_ratio"]
    threads = min(cap, max(1, int(cap * ratio)))
    parallel = mp if not have_cores else min(mp, max(1, int(free_cores // threads)))
    out.update(threads=threads, parallel=parallel)
    if threads < cap or parallel < mp:
        out.update(action="throttle", reason="low_headroom")
    return out
